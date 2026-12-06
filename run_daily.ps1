# Run daily: fetch threads, describe new photos, rebuild the topic graph,
# then commit and push so GitHub Pages + Muse (reading needs-reply.md /
# needs-like.md) stay current.
# Register this script with Task Scheduler (see README.md).

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$env:PHOTO_STYLES_PUBLISHER = "1"
$env:PHOTO_RATINGS_PUBLISHER = "1"
$env:PIPELINE_RUN_ID = [guid]::NewGuid().ToString()
$env:GIT_TERMINAL_PROMPT = "0"

function Publish-Outputs {
    git add data/needs-reply.md data/needs-like.md data/actions.md data/topics.md data/threads data/history data/photo-styles.json data/photo-ratings.json docs/graph.json
    if ($LASTEXITCODE -ne 0) { throw "Could not stage generated output." }
    $generated = @("data/needs-reply.md", "data/needs-like.md", "data/actions.md",
        "data/topics.md", "data/threads/", "data/history/", "data/photo-styles.json", "data/photo-ratings.json", "docs/graph.json")
    $staged = @(git diff --cached --name-only)
    if ($LASTEXITCODE -ne 0) { throw "Could not inspect staged paths." }
    foreach ($path in $staged) {
        $allowed = $false
        foreach ($output in $generated) {
            if ($path -ceq $output -or ($output.EndsWith("/") -and $path.StartsWith($output, [StringComparison]::Ordinal))) {
                $allowed = $true
                break
            }
        }
        if (-not $allowed) { throw "Unrelated staged changes; nothing committed or pushed." }
    }
    git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) {
        Write-Host "No changes to commit."
        return
    }
    if ($LASTEXITCODE -ne 1) { throw "Could not inspect staged output." }
    git commit -m "Update thread topic graph ($(Get-Date -Format 'yyyy-MM-dd HH:mm'))"
    if ($LASTEXITCODE -ne 0) { throw "Could not commit generated output." }
    git push $remote "HEAD:$remoteRef"
    if ($LASTEXITCODE -ne 0) { throw "Push failed; local commit retained. Resolve before restarting." }
}

[IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot "cache")) | Out-Null
$lock = [IO.File]::Open((Join-Path $PSScriptRoot "cache\pipeline.lock"),
    [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
try {
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) { throw "Review pre-staged changes before running the publisher." }
    $branch = git symbolic-ref --quiet --short HEAD
    if ($LASTEXITCODE -ne 0) { throw "Publishing requires a branch." }
    $remote = git config --get "branch.$branch.remote"
    if ($LASTEXITCODE -ne 0 -or $remote -eq ".") { throw "Publishing requires a remote upstream." }
    $remoteRef = git config --get "branch.$branch.merge"
    if ($LASTEXITCODE -ne 0) { throw "Publishing requires an upstream ref." }
    $upstream = git rev-parse --symbolic-full-name '@{upstream}'
    if ($LASTEXITCODE -ne 0) { throw "Publishing requires an upstream branch." }
    git fetch $remote "${remoteRef}:${upstream}"
    if ($LASTEXITCODE -ne 0) { throw "Could not fetch the publishing upstream." }
    $unpushed = @(git rev-list '@{upstream}..HEAD')
    if ($LASTEXITCODE -ne 0) { throw "Publishing requires a branch with an upstream." }
    if ($unpushed.Count) { throw "Unpushed commits exist; review and push them before another run." }
    git merge --ff-only '@{upstream}'
    if ($LASTEXITCODE -ne 0) { throw "Could not fast-forward the publishing branch." }
    foreach ($stage in @("graph", "vision")) {
        & "$PSScriptRoot\.venv\Scripts\python.exe" -m src.main --stage $stage
        if ($LASTEXITCODE -ne 0) { throw "Pipeline $stage stage failed; not publishing its output." }
        Publish-Outputs
    }
} finally {
    $lock.Dispose()
}
