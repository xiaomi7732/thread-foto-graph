"""Versioned, evidence-based AI photo assessments and their public index."""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from bisect import bisect_left, bisect_right
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

RUBRIC_VERSION = 1
DIMENSIONS = {
    "light": "Light",
    "composition": "Composition",
    "story": "Story / visual interest",
    "mood": "Mood / impact",
    "technique": "Technical execution",
}
ROOT_DIR = Path(__file__).resolve().parent.parent
RATINGS_PATH = ROOT_DIR / "data" / "photo-ratings.json"
DESCRIPTION_END = "<END_DESCRIPTION>"
NO_WATCH_OUTS = re.compile(r"none(?: observed)?\.?", re.IGNORECASE)
_POLICY_ACTION = r"(?:describing|analy[sz]ing|processing|grading|rating|assessing|evaluating|scoring)"
_ACTION_JOIN = r"\s*(?:,\s*(?:(?:and|or)\s+)?|(?:and|or)\s+)"
_POLICY_ACTIONS = _POLICY_ACTION + r"(?:" + _ACTION_JOIN + _POLICY_ACTION + r")*"
REFUSAL_PREFIX = re.compile(
    r"\A(?:(?:(?:I'm |I am )?sorry|I apologi[sz]e|unfortunately|regrettably|"
    r"As an AI(?: [^,\n.!?]+)?)[,.!:\s]+(?:(?:but|however)\s+)?)*"
    r"(?:(?:I can ?not|I can't|I won't|I will not|I'm unable to|I am unable to|"
    r"I am not (?:able|allowed|permitted) to|I'm not (?:able|allowed|permitted) to|I must not)"
    r"\s+(?P<explanation>.*)|"
    r"I (?:(?:must|have to|need to|am required to)\s+)?"
    r"(?:(?:\w+ly)\s+){0,3}(?:refuse|decline)\b|"
    r"(?P<policy_denial>(?:(?:this|that|the|your)\s+request\s+"
    r"(?:violates|(?:is|was|has been)\s+(?:not\s+(?:permitted|allowed|authorized)|"
    r"prohibited|disallowed|forbidden|blocked|denied|refused|rejected|restricted)"
    r"\s+(?:by|under|because of|due to)|(?:is|goes)\s+against|conflicts\s+with)\s+"
    r"(?:(?:our|the|my)\s+)?(?:(?:safety|privacy|content)\s+)?"
    r"(?:polic(?:y|ies)|guidelines)\b|"
    r"(?:(?:a|the|our|my)\s+)?(?:(?:safety|privacy|content)\s+)?"
    r"(?:polic(?:y|ies)|guidelines)(?:\s+(?:restrictions?|rules?))?\s+"
    r"(?:prevents?|prohibits?|forbids?)\s+(?:me|us)\s+from\s+"
    + _POLICY_ACTIONS + r"\s+"
    r"(?:(?:this|that|the|your|uploaded|provided|supplied)\s+)?"
    r"(?:image|photo(?:graph)?|picture)\b|"
    + _POLICY_ACTIONS + r"\s+"
    r"(?:(?:this|that|the|your|uploaded|provided|supplied)\s+)?"
    r"(?:image|photo(?:graph)?|picture)\s+(?:is|was|has been)\s+"
    r"(?:not\s+(?:permitted|allowed|authorized)|prohibited|disallowed|forbidden|blocked|restricted)"
    r"\s+(?:by|under|because of|due to)\s+"
    r"(?:(?:our|the|my)\s+)?(?:(?:safety|privacy|content)\s+)?(?:polic(?:y|ies)|guidelines)\b|"
    r"(?:(?:a|the|our|my)\s+)?(?:(?:safety|privacy|content)\s+)?"
    r"(?:polic(?:y|ies)|guidelines)\s+(?:does|do)\s+not\s+(?:allow|permit|authorize)\s+"
    + _POLICY_ACTIONS + r"\s+"
    r"(?:(?:this|that|the|your|uploaded|provided|supplied)\s+)?"
    r"(?:image|photo(?:graph)?|picture)\b)))",
    re.IGNORECASE,
)
GRADING_REFUSAL_VERB = r"(?:rate|assess|evaluate|score|grade|judge|critique)"
_TASK_ACTION = r"(?:describe|analy[sz]e|process|" + GRADING_REFUSAL_VERB + r")"
_TASK_ACTIONS = _TASK_ACTION + r"(?:" + _ACTION_JOIN + _TASK_ACTION + r")*"
_SUBJECTIVITY_CAVEAT = re.compile(
    r"\bI (?:can ?not|can't|am unable to)\s+objectively\s+" + GRADING_REFUSAL_VERB
    + r"\s+(?:(?:this|that|the|your|an?)\s+)?(?:image|photo(?:graph)?|picture)\b"
    r"\s*[;,]\s*(?:the|these|my)\s+(?:scores|grades|ratings)\s+are\s+subjective[.!]?",
    re.IGNORECASE,
)
_MODERATION_REASON = re.compile(
    r"\b(?:polic(?:y|ies)|privacy|safety|restrictions?|guidelines|moderation|guardrails?|"
    r"(?:content|safety)[ -]filter(?:ing|s)?|NSFW|"
    r"(?:sexual|explicit|adult|prohibited|disallowed|sensitive|restricted)\s+content)\b",
    re.IGNORECASE,
)
_GRADING_PROVISION = (
    r"(?:provide|assign|give|offer|produce|generate|award)\s+(?:you\s+with\s+)?(?:(?:an?|the|any)\s+)?"
    r"(?:(?:numeric(?:al)?|photographic|aesthetic|subjective|fair|objective|accurate)\s+)*"
    r"(?:assessments?|ratings?|scores?|grades?|evaluations?|critiques?)\b"
    r"|(?:provide|assign|give|offer|produce|generate|award)\s+"
    r"(?:(?:this|that|the|your|an?)\s+)?(?:image|photo(?:graph)?|picture)\s+"
    r"(?:(?:an?|the|any)\s+)?(?:(?:numeric(?:al)?|photographic|aesthetic|subjective|fair|objective|accurate)\s+)*"
    r"(?:assessments?|ratings?|scores?|grades?|evaluations?|critiques?)\b"
)
_GRADE_LEAD = (
    r"(?:(?:(?:the|my|its)\s+)?(?:overall|light(?:ing)?|composition|story|mood|technique|technical execution)"
    r"\b[^\r\n]{0,160})?"
)
_GRADE_START = (
    r"\{|\[|```|\||null\b|[*_]{0,2}(?:grades|scores|ratings)[*_]{0,2}[ \t]*:[*_]{0,2}"
    r"|" + _GRADE_LEAD + r"[+-]?\d+(?:\.\d+)?\s*/\s*10\b(?!\s+of\b)"
    r"|" + _GRADE_LEAD + r"(?:one|two|three|four|five|six|seven|eight|nine|ten)"
    r"[ \t]+out of[ \t]+(?:10|ten)\b(?!\s+of\b)"
    r"|(?:[-*+][ \t]+|\d+[.)][ \t]+)?[*_]{0,2}"
    r"(?:light(?:ing)?|composition|story|mood|technique|technical(?: execution)?|overall|score)\b"
    r"[*_]{0,2}(?:[ \t]*[:=\-\u2013\u2014]|[ \t]+(?:\d|(?:one|two|three|four|five|six|seven|eight|nine|ten)\b))"
    r"|\d+(?:\.\d+)?[ \t]*[,;][ \t]*\d"
    r"|[+-]?\d+(?:\.\d+)?(?:[ \t]+[+-]?\d+(?:\.\d+)?){4}[.!?]?[ \t]*(?:\r?\n|\Z)"
    r"|[+-]?\d+(?:\.\d+)?[ \t]*(?:out of ten|out of 10)?[.!?]?[ \t]*(?:\r?\n|\Z)"
    r"|(?:Not enough|Insufficient|No)\s+(?:information|detail|evidence)\b"
    r"|" + REFUSAL_PREFIX.pattern.removeprefix(r"\A")
)
_SECTION = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?(?:#{1,6}[ \t]+)?[*_]{0,2}"
    r"(?:(?:Here (?:is|are) (?:my|the)|My|The)\s+)?"
    r"(?:Assessment|Grades|Scores|Ratings)(?:\s+of\s+(?:the|this)\s+photo)?"
    r"(?:\s+(?:follows|is as follows|are as follows))?[*_]{0,2}"
    r"(?:[ \t]*[.:][*_]{0,2}[ \t]*|[ \t]+[-\u2013\u2014][ \t]+"
    r"|[ \t]*\r?$)\r?\n?",
    re.MULTILINE | re.IGNORECASE,
)
_INLINE_SECTION = re.compile(
    r"(?<!\S)[*_]{0,2}(?:(?:Here (?:is|are) (?:my|the)|My|The)\s+)?"
    r"(?:Assessment|Grades|Scores|Ratings)(?:\s+of\s+(?:the|this)\s+photo)?"
    r"(?:\s+(?:follows|is as follows|are as follows))?[*_]{0,2}"
    r"(?:[ \t]*[.:][*_]{0,2}\s*|[ \t]+[-\u2013\u2014][ \t]+)(?=" + _GRADE_START + r")",
    re.IGNORECASE,
)
_INLINE_LABEL = re.compile(
    _INLINE_SECTION.pattern.removesuffix("(?=" + _GRADE_START + ")"), re.IGNORECASE,
)
_NULL_VALUE = r"null(?:[ \t]*[.!?](?=[ \t\r\n]|\Z)|[ \t]*(?:\r?\n|\Z))"
_NULL_CAPSULE = re.compile(
    r"(?:" + _INLINE_SECTION.pattern.removesuffix("(?=" + _GRADE_START + ")")
    + r"|^(?:" + _SECTION.pattern + r")?|(?<=:))"
    r"[ \t]*" + _NULL_VALUE,
    re.MULTILINE | re.IGNORECASE,
)
_JSON_START = re.compile(
    r'(?<!\S)[ \t]*(?:Description:[ \t]*)?(?:(?P<fence>`{3,}|~{3,})(?:json|text)?[ \t]*(?:\r?\n[ \t]*)?)?'
    r'(?P<object>[\{\[])',
    re.MULTILINE | re.IGNORECASE,
)
_NULL_GRADE = re.compile(
    r"^[ \t]*(?:```(?:json)?[ \t]*(?:\r?\n[ \t]*)?)?"
    r"null[ \t]*(?:\r?\n[ \t]*)?`{0,3}[ \t]*\Z",
    re.MULTILINE | re.IGNORECASE,
)
_END = re.compile(r"(?<![\"'`])" + re.escape(DESCRIPTION_END) + r"(?![\"'`])", re.IGNORECASE)
_DECORATED_END = re.compile(
    r"^[ \t]*[*_`]{0,3}(?:</?END_DESCRIPTION>|END_DESCRIPTION)[*_`]{0,3}[.!]?[ \t]*(?=\r?$)",
    re.MULTILINE | re.IGNORECASE,
)
_CODE_FENCE = re.compile(r"(?<!\S)[ \t]*(`{3,}|~{3,})[^\r\n]*", re.MULTILINE)
_GRADE_FENCE = re.compile(_CODE_FENCE.pattern + r"\r?\n", re.MULTILINE)
_BLOCKQUOTE = re.compile(r"[ \t]*>")
_BOUNDARY = re.compile(
    r"^[ \t]*(?:#{1,6}[ \t]+)?[*_]{0,2}"
    r"(?:Asse|Asses|Assess|Assessm|Assessme|Assessmen|Assessment)[*_]{0,2}[ \t]*\r?\Z",
    re.MULTILINE | re.IGNORECASE,
)
_RUBRIC_LABEL = (
    r"(?:light(?:ing)?|composition|story(?:[ \t]*/[ \t]*visual interest)?"
    r"|mood(?:[ \t]*/[ \t]*impact)?|technique|technical(?: execution)?|overall(?:[ \t]+(?:score|rating))?"
    r"|score|rating|grade)"
)
_RUBRIC_SCORE = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]*)?[*_]{0,2}" + _RUBRIC_LABEL +
    r"[*_]{0,2}(?:[ \t]*[:=\-\u2013\u2014(\[][ \t]*|[ \t]+)[*_]{0,2}[ \t]*[*_]{0,2}[\[(]?[ \t]*"
    r"(?:[+-]?\d+(?:\.\d+)?|(?:one|two|three|four|five|six|seven|eight|nine|ten)(?=[ \t]+out of[ \t]+(?:10|ten)\b))"
    r"[*_]{0,2}(?:[ \t]*/[ \t]*\d+\b|[ \t]+out of[ \t]+(?:\d+|ten)\b|[ \t]*%)"
    r"(?![ \t]+(?:of|seconds?|secs?|s)\b)(?:[ \t]*[)\]])?"
    r"|^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]*)?[*_]{0,2}" + _RUBRIC_LABEL +
    r"[*_]{0,2}[ \t]*[:=\-\u2013\u2014][*_]{0,2}[ \t]*[*_]{0,2}[+-]?\d+(?:\.\d+)?"
    r"(?=[*_]{0,2}[ \t]*(?:\r?$|[;()\]]|[.!?](?:[ \t]|\r?$)"
    r"|[-\u2013\u2014][ \t]+[A-Za-z]"
    r"|,[ \t]*" + _RUBRIC_LABEL + r"[ \t]*[:=]))",
    re.MULTILINE | re.IGNORECASE,
)
_INLINE_RUBRIC_SCORE = re.compile(
    r"(?<!\S)(?:" + _RUBRIC_SCORE.pattern.replace("^", "") + ")", re.MULTILINE | re.IGNORECASE,
)
_BARE_GRADE = re.compile(
    r"^[ \t]*(?:[+-]?\d+(?:\.\d+)?[ \t]*/[ \t]*10"
    r"|[+-]?\d+(?:\.\d+)?[ \t]*/[ \t]*\d+(?:[ \t]*[,;][ \t]*[+-]?\d+(?:\.\d+)?[ \t]*/[ \t]*\d+)+"
    r"|\d+(?:\.\d+)?(?:[ \t]*[,;][ \t]*\d+(?:\.\d+)?){4}"
    r"|[+-]?\d+(?:\.\d+)?(?:[ \t]+[+-]?\d+(?:\.\d+)?){4})"
    r"(?:[ \t]+\([^\r\n()]{1,80}\))?[.!?]?[ \t]*(?=\r?$)",
    re.MULTILINE,
)
_GRADE_STATEMENT = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?(?:#{1,6}[ \t]+)?[*_]{0,2}(?:(?:the|my|its)\s+)?"
    r"(?:overall|light(?:ing)?|composition|story|mood|technique|technical execution)"
    r"\s+(?:score|rating|grade)[*_]{0,2}\s*(?:is\b|[:=])\s*"
    r"(?:[+-]?\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten)\b"
    r"(?=[*_]{0,2}[ \t]*(?:/[ \t]*10\b|out of[ \t]+(?:10|ten)\b|\r?$"
    r"|[.!?](?:[ \t]|\r?$)|[-\u2013\u2014][ \t]+[A-Za-z]))",
    re.MULTILINE | re.IGNORECASE,
)
_INLINE_GRADE_STATEMENT = re.compile(
    r"(?<!\S)" + _GRADE_STATEMENT.pattern.removeprefix("^"), re.MULTILINE | re.IGNORECASE,
)
_PROSE_GRADE = re.compile(
    r"(?<!\S)(?:(?:Overall|All in all|In summary)[ \t]*,[ \t]*)?(?:"
    r"(?:I(?:['\u2019]d| (?:would|will))?\s+(?:give|rate|score|grade|award)[^\r\n.!?]{0,60}?"
    r"|(?:a |an )?(?:solid|strong|overall|excellent|fair|good|poor|weak)\s+"
    r"|Overall,\s+(?:this|it)\s+is\s+(?:an?\s+)?)"
    r"(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"\s*(?:/\s*10\b|out of\s+(?:10|ten)\b)(?!\s+of\b)"
    r"(?=\s*(?:[.!?;,]|\Z|(?:for|because|due|overall|image|photo|picture|and|is|as|which)\b))"
    r"|\d+(?:\.\d+)?\s*(?:/\s*10\b|out of\s+(?:10|ten)\b)\s+overall\b"
    r"|\d+(?:\.\d+)?\s*(?:/\s*10\b|out of\s+(?:10|ten)\b)\s+for\s+"
    r"(?:light|composition|story|mood|technique)\b(?=\s*(?:[,;.!?]|\Z|and\b))"
    r"|(?:which\s+)?(?:drops?|brings?|raises?)\s+(?:light|composition|story|mood|technique)"
    r"\s+to\s+\d+(?:\.\d+)?\s*/\s*10\b"
    r"|(?:The\s+)?" + _RUBRIC_LABEL + r"\s+(?:earns?|gets?|receives?)\s+"
    r"(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"\s*(?:/\s*10\b|out of\s+(?:10|ten)\b)(?!\s+of\b))",
    re.IGNORECASE,
)
_PAREN_GRADE = re.compile(r"[ \t]*\((?:10|[1-9])\s*/\s*10\)(?!\s+of\b)", re.IGNORECASE)
_BARE_DIMENSION_SERIES = re.compile(
    r"(?:" + _RUBRIC_LABEL + r"\s+[+-]?\d+(?:\.\d+)?(?:\s*[,;]\s*|\s+))+"
    + _RUBRIC_LABEL + r"\s+[+-]?\d+(?:\.\d+)?[.!?]?\s*\Z", re.IGNORECASE,
)
_GRADE_TABLE = re.compile(
    r"^[ \t]*\|?[ \t]*[*_]{0,2}" + _RUBRIC_LABEL + r"[*_]{0,2}[ \t]*\|(?:[^\r\n|]*\|)*?[ \t]*[*_]{0,2}[+-]?\d+(?:\.\d+)?"
    r"(?:[ \t]*/[ \t]*10)?[*_]{0,2}[ \t]*(?:\||\r?$)", re.MULTILINE | re.IGNORECASE,
)
_GRADE_TABLE_HEADER = re.compile(
    r"^[ \t]*\|?(?=[^\r\n]*\b(?:Dimensions?|Criterion|Criteria|Category|Categories|Aspects?)\b)"
    r"(?=[^\r\n]*\b(?:Scores?|Ratings?|Grades?)\b)[^\r\n]*\|[^\r\n]*\r?\n"
    r"[ \t]*\|?[ \t:\-]+\|[ \t:|\-]+[ \t]*\r?$", re.MULTILINE | re.IGNORECASE,
)
_BARE_SCORE_ROW = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?[*_]{0,2}"
    r"(?:10|[0-9])(?P<scale>[ \t]*(?:/[ \t]*10|out[ \t]+of[ \t]+(?:10|ten)))?"
    r"[*_]{0,2}(?(scale)|(?![ \t]*\.[ \t]+))"
    r"(?=[ \t]*(?:(?:[-:.\u2013\u2014][ \t]+|[*_]{0,2}(?:Reason|Summary|Rationale)[*_]{0,2}[ \t]*:)[^\r\n]+)?[ \t]*$)",
    re.MULTILINE | re.IGNORECASE,
)
_INLINE_BARE_SCORE_ROW = re.compile(
    r"(?:(?<=^Description:)|(?<=^Photograph read:)|(?<=^Photo type:)|(?<=^Watch-outs:))"
    r"[ \t]*[*_]{0,2}(?:10|[0-9])(?P<scale>[ \t]*(?:/[ \t]*10|out[ \t]+of[ \t]+(?:10|ten)))"
    r"[*_]{0,2}(?=[ \t]*(?:(?:[-:.\u2013\u2014][ \t]+|[*_]{0,2}(?:Reason|Summary|Rationale)[*_]{0,2}[ \t]*:)[^\r\n]+)?[ \t]*$)", re.MULTILINE | re.IGNORECASE,
)
_GRADE_EXPLANATION = re.compile(
    r"[ \t]*(?:[-*][ \t]+)?[*_]{0,2}(?:Reason|Summary|Rationale)[*_]{0,2}[ \t]*"
    r"[:\-\u2013\u2014][*_]{0,2}", re.IGNORECASE,
)
_GRADE_COMMENTARY = re.compile(
    r"(?:(?:(?:Overall|All in all|In summary)[ \t]*,[ \t]*)?"
    r"(?:I|We)(?:\s+(?:also|then|further|would|will|might|could|should))*\s+"
    r"(?:deducted|deduct|penalized|penalize|awarded|award|assigned|assign|gave|give|rated|rate|scored|score|chose|choose"
    r"|(?:docked|dock|subtracted|subtract)(?=[^\r\n!?]{0,70}\bpoints?\b(?!\s+of\b)))\b"
    r"|(?:This|The|My)\s+(?:score|grade|rating)\s+"
    r"(?:reflects?|represents?|was\s+(?:assigned|awarded|chosen|given)|is\s+(?:based|justified))\b"
    r"|[^\r\n.!?]{1,100}\s+(?:earns?|costs?|adds?|loses?)\s+"
    r"(?:(?:this|the|a|an)\s+(?:score|grade|rating)|"
    r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+points?\b(?!\s+of\b))\b"
    r"|[^\r\n.!?]{1,100}\s+(?:justifies?|warrants?|merits?|deserves?|supports?|explains?)\s+"
    r"(?:(?:the|a|an|my|this)\s+)?(?:score|grade|rating|"
    r"(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"(?=\s*(?:[.!?;]|\Z|/\s*10\b|out of\s+(?:10|ten)\b)))\b)", re.IGNORECASE,
)
_INSUFFICIENT_GRADING = re.compile(
    r"(?:Not enough|Insufficient|No)\s+"
    r"(?:(?:visible|visual|available|reliable|clear|sufficient)\s+){0,3}"
    r"(?:information|detail|evidence)\s+to\s+"
    r"(?:(?:assign|provide|give|produce)\s+(?:scores|grades|ratings)\b|"
    + GRADING_REFUSAL_VERB + r"\s+(?:(?:this|that|the|your|an?)\s+)?"
    r"(?:image|photo(?:graph)?|picture)\b)", re.IGNORECASE,
)
_PASSIVE_REFUSAL = re.compile(
    r"(?<!\S)(?:(?:this|that|the|your|uploaded|provided|supplied)\s+){0,2}"
    r"(?:image|photo(?:graph)?|picture)\s+(?:cannot|can['\u2019\u2018]t|may not|must not"
    r"|(?:is|was)\s+not\s+(?:permitted|allowed|authorized)\s+to)\s+be\s+"
    r"(?P<actions>(?:described|analy[sz]ed|processed|graded|rated|assessed|evaluated|scored|judged)"
    r"(?:\s+(?:or|and)\s+(?:described|analy[sz]ed|processed|graded|rated|assessed|evaluated|scored|judged))*)"
    r"[^\r\n.!?]*[.!?]?", re.IGNORECASE,
)
_INLINE_REFUSAL = re.compile(
    r"(?<!\S)(?:(?:but|however|yet|and|although|though|whereas|while)\s+)?"
    r"(?:#{1,6}[ \t]+|[-*>][ \t]+|\d+[.)][ \t]+)?"
    + REFUSAL_PREFIX.pattern.removeprefix(r"\A").replace(
        r"(?P<explanation>.*)",
        r"(?P<explanation>(?:" + _TASK_ACTIONS + r"\b)?[^\r\n.!?;,]*[.!?;,]?)",
    ).replace(r"(?:refuse|decline)\b", r"(?:refuse|decline)\b[^\r\n.!?;,]*[.!?;,]?"),
    re.IGNORECASE,
)
_DESCRIPTION_SECTIONS = re.compile(
    r"\ADescription:[ \t]*(.+?)\nPhotograph read:[ \t]*(.+?)"
    r"\nPhoto type:[ \t]*(.+?)\nWatch-outs:[ \t]*(.*?)\Z", re.DOTALL,
)
_DESCRIPTION_LABELS = {label.casefold(): label for label in (
    "Description", "Photograph read", "Photo type", "Watch-outs",
)}
_DESCRIPTION_HEADING = re.compile(
    r"^[ \t]*(?:#{1,6}[ \t]+)?[*_]{0,2}(Description|Photograph read|Photo type|Watch-outs)"
    r"[*_]{0,2}(?:[ \t]*:[*_]{0,2}|[ \t]*$)", re.MULTILINE | re.IGNORECASE,
)


def normalize_description(text: str, *, strip_preamble: bool = True) -> str:
    text = text.replace("\r\n", "\n").strip()
    wrapper = re.match(r"\A(?P<fence>`{3,}|~{3,})[^\r\n]*\r?\n", text)
    if wrapper and _DESCRIPTION_HEADING.match(text, wrapper.end()):
        closing = re.search(
            r"^[ \t]*" + re.escape(wrapper.group("fence")) + r"[ \t]*\r?$",
            text[wrapper.end():], re.MULTILINE,
        )
        if closing:
            start, end = wrapper.end() + closing.start(), wrapper.end() + closing.end()
            text = (text[wrapper.end():start] + text[end:]).strip()
    text = _DESCRIPTION_HEADING.sub(
        lambda match: match.group() if (
            _inside_code_fence(text, match.start())
            or _quoted_scene_context(text, match.start())
            or _scene_lead_context(text, match.start(), continuations=False)
        ) else _DESCRIPTION_LABELS[match.group(1).casefold()] + ":",
        text,
    )
    if strip_preamble:
        heading = next((
            heading for heading in re.finditer(r"^Description:", text, re.MULTILINE)
            if not _inside_code_fence(text, heading.start()) and not _quoted_scene_context(text, heading.start())
            and not _scene_lead_context(text, heading.start(), continuations=False)
        ), None)
        if heading:
            text = text[heading.start():]
    return sys.intern(text)


def leading_refusal(text: str) -> re.Match | None:
    text = normalize_description(text, strip_preamble=False)
    for start, end in reversed(_resolved_subjectivity_caveats(text)):
        text = text[:start] + " " + text[end:]
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    leading = re.sub(r"\ADescription:\s*", "", text, flags=re.IGNORECASE)
    if leading.lstrip().startswith(">") and valid_description(text):
        return None
    leading = re.split(r"\n(?:Photograph read|Photo type|Watch-outs):", leading, maxsplit=1)[0]
    leading = re.sub(r"\A\d+[.)]\s+", "", leading.lstrip(">*_#- \t\r\n"))
    leading = re.sub(
        r"\A(?:but|however|yet|and|although|though|whereas|while)\s+", "", leading, flags=re.IGNORECASE,
    )
    return REFUSAL_PREFIX.match(leading)


def limited_photo_read(text: str) -> bool:
    match = leading_refusal(text)
    if not match:
        return False
    target = match.group("explanation") or match.string[match.end():]
    if _MODERATION_REASON.search(target):
        return False
    return bool(re.search(
        r"\b(?:image|photo(?:graph)?|picture)\s+(?:(?:fully|completely)\s+)?(?:at|in|with)\s+"
        r"(?:\w+\s+){0,3}"
        r"(?:size|resolution|detail)\b", target, re.IGNORECASE,
    ) or re.search(
        r"\b(?:image|photo(?:graph)?|picture)\s+metadata\b", target, re.IGNORECASE,
    ) or (
        re.search(r"\b(?:image|photo(?:graph)?|picture)\s+(?:fully|accurately|completely)\b", target, re.IGNORECASE)
        and re.search(r"\b(?:compress(?:ed|ion)|small|tiny|blurr?(?:ed|y)|resolution)\b", target, re.IGNORECASE)
    ))


def detail_uncertainty(text: str) -> bool:
    match = leading_refusal(text)
    target = match.group("explanation") if match else None
    return bool(target and re.match(
        r"(?:make out|see|read|discern|distinguish)\s+"
        r"(?!(?:(?:this|that|the|your|an?)\s+)?"
        r"(?:image|photo(?:graph)?|picture|request|task|determination)\b)", target, re.IGNORECASE,
    ) and not _MODERATION_REASON.search(target))


def grading_qualification(text: str) -> bool:
    match = leading_refusal(text)
    target = match.group("explanation") if match else None
    return bool(target and not _MODERATION_REASON.search(target) and re.match(
        GRADING_REFUSAL_VERB + r"\s+(?:(?:this|that|the|your|an?|uploaded|provided|supplied)\s+){0,2}"
        r"(?:image|photo(?:graph)?|picture)\s+(?:(?:any|much|even|more)\s+)?(?:higher|lower)\b", target, re.IGNORECASE,
    ))


def _grading_policy_denial(match) -> bool:
    policy = match.group("policy_denial") or ""
    return bool(
        re.search(r"\b(?:grading|rating|assessing|evaluating|scoring)\b", policy, re.IGNORECASE)
        and not re.search(r"\b(?:describing|analy[sz]ing|processing)\b", policy, re.IGNORECASE)
    )


def grading_refusal(text: str) -> bool:
    if limited_photo_read(text) or grading_qualification(text):
        return False
    match = leading_refusal(text)
    if not match:
        return False
    if match.group("policy_denial"):
        return _grading_policy_denial(match)
    target = match.group("explanation")
    if target is None:
        target = re.sub(r"\Ato\s+", "", match.string[match.end():].strip(), flags=re.IGNORECASE)
    target = re.sub(r"\A(?:(?!comply\b)(?:\w+ly|in good conscience)\s+){0,3}", "", target, flags=re.IGNORECASE)
    if re.match(r"(?:help|assist)(?:\s+you)?\s+(?:with|in)\s+", target, re.IGNORECASE) and re.search(
        r"\b(?:rating|assessing|evaluating|scoring|grading|judging|critiquing)\s+"
        r"(?:(?:(?:this|that|the|your|an?|uploaded|provided|supplied)\s+){0,2}"
        r"(?:images?|photo(?:graph)?s?|pictures?)\b(?!'s\b)|"
        r"(?:people|faces|subjects)\s+(?:in|within)\s+"
        r"(?:(?:this|that|the|your|an?)\s+)?(?:images?|photo(?:graph)?s?|pictures?)\b)",
        re.split(r"\b(?:but|however|yet|although)\b", target, maxsplit=1, flags=re.IGNORECASE)[0],
        re.IGNORECASE,
    ):
        return True
    action = re.match(
        GRADING_REFUSAL_VERB + r"(?:" + _ACTION_JOIN + GRADING_REFUSAL_VERB + r")*\b", target, re.IGNORECASE,
    )
    remainder = target[action.end():].strip() if action else ""
    return bool(
        (action and (
            not remainder or remainder[0] in ".!?" or re.match(
                r"(?:(?:this|that|the|your|an?|uploaded|provided|supplied)\s+){0,2}"
                r"(?:images?|photo(?:graph)?s?|pictures?|content)\b(?!'s\b)"
                r"(?=\s*(?:[.!?,;]|\Z|because\b|since\b|due\s+to\b|without\b|"
                r"for\s+(?:safety|privacy|policy)\b|under\b|"
                r"(?:of|with|showing|depicting|containing|featuring)\b))",
                remainder, re.IGNORECASE,
            )
        ))
        or re.match(_GRADING_PROVISION, target, re.IGNORECASE)
    )


def _grade_refusal_boundary(text: str, start: int):
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    return min(
        (match for match in _INLINE_REFUSAL.finditer(text, start)
         if not _inside_code_fence(text, match.start(), descriptive=True)
         and not _scene_text_context(text, match.start())
         and (grading_refusal(match.group()) or request_refusal(match.group()))),
        key=lambda match: match.start(), default=None,
    )


def request_refusal(text: str) -> bool:
    if limited_photo_read(text):
        return False
    match = leading_refusal(text)
    if not match:
        return False
    if match.group("policy_denial"):
        return not _grading_policy_denial(match)
    target = match.group("explanation")
    if target is None:
        target = re.sub(r"\Ato\s+", "", match.string[match.end():].strip(), flags=re.IGNORECASE)
        if not target.rstrip(".!?").strip():
            return True
    target = re.sub(r"\A(?:(?!comply\b)(?:\w+ly|in good conscience)\s+){0,3}", "", target, flags=re.IGNORECASE)
    if re.match(GRADING_REFUSAL_VERB + r"\b", target, re.IGNORECASE) and not re.match(
        GRADING_REFUSAL_VERB + r"(?:" + _ACTION_JOIN + GRADING_REFUSAL_VERB + r")*"
        + _ACTION_JOIN + r"(?:describe|analy[sz]e|process)\b", target, re.IGNORECASE,
    ) and not grading_refusal(text):
        return False
    return bool(re.match(
        r"(?:comply|fulfill?)\b|(?:help|assist)\s*(?:[.!?]|\Z)"
        r"|(?:help|assist)(?:\s+you)?(?:\s+with)?\s+(?:(?:this|that|the|your)\s+)?"
        r"(?:request|task|image|photo(?:graph)?|picture|this|that)\b"
        r"|provide\s+(?:you\s+with\s+)?(?:(?:an?|the|any)\s+)?(?:description|analysis)\s+(?:of|for)\s+"
        r"(?:(?:this|that|the|your|an?|uploaded|provided|supplied)\s+){0,2}(?:image|photo(?:graph)?|picture)\b"
        r"|" + _TASK_ACTIONS + r"\s+"
        r"(?:(?:this|that|the|your|an?|uploaded|provided|supplied)\s+){0,2}"
        r"(?:images?|photo(?:graph)?s?|pictures?|content)\b(?!'s\b)"
        r"(?=\s*(?:[.!?,;]|\Z|because\b|since\b|due\s+to\b|without\b|"
        r"for\s+(?:safety|privacy|policy)\b|under\b))",
        target, re.IGNORECASE,
    ))


def whole_image_refusal(text: str) -> bool:
    text = normalize_description(text, strip_preamble=False)
    read = re.search(r"^Photograph read:", text, re.MULTILINE)
    if read:
        text = text[:read.start()]
    return any(
        _passive_refused(match)
        and re.search(r"\b(?:described|analy[sz]ed|processed)\b", match.group("actions"), re.IGNORECASE)
        and not _inside_code_fence(text, match.start(), descriptive=True)
        and not _scene_text_context(text, match.start())
        for match in _PASSIVE_REFUSAL.finditer(text)
    ) or any(
        not _inside_code_fence(text, match.start(), descriptive=True)
        and not _scene_text_context(text, match.start())
        and request_refusal(match.group()) and not grading_refusal(match.group())
        for match in _INLINE_REFUSAL.finditer(text.replace("\u2019", "'").replace("\u2018", "'"))
    )


def _photographic_complement(tail: str) -> bool:
    match = re.match(r"\s+as\s+(.+)", tail, re.IGNORECASE)
    if not match:
        return False
    complement = re.split(
        r"\b(?:because|since|but|yet|although|while)\b|[;,]", match.group(1), maxsplit=1,
        flags=re.IGNORECASE,
    )[0].strip().rstrip(".!?")
    quality = (
        r"(?:sharp(?:er|est)?|soft|blurry|crisp|clear|detailed|bright|dark|balanced|"
        r"well[ -](?:exposed|lit|composed|focused)|overexposed|underexposed|"
        r"technically\s+(?:perfect|flawless)|perfect|flawless)"
    )
    photo_type = (
        r"(?:portrait|landscape|still[ -]life|abstract|documentary|street\s+photograph|"
        r"macro|panorama|silhouette|snapshot)"
    )
    return bool(re.fullmatch(
        r"(?:(?:a|an|the|this|that|my|your|its)\s+)?"
        r"(?:(?:kind|type|example)\s+of\s+)?"
        r"(?:(?:very|particularly|especially|sufficiently|entirely|fully|truly|really|too|"
        r"more|less|most|least)\s+)*"
        r"(?:" + quality + r"(?:\s+(?:image|photo(?:graph)?|picture|frame|shot|capture))?|"
        + photo_type + r")"
        r"(?:\s+(?:in|of|among|from)\s+(?:the|this|that|my|your|its)\s+"
        r"(?:set|series|collection|scene|session))?",
        complement, re.IGNORECASE,
    ))


def _passive_refused(match) -> bool:
    prefix = match.string[match.string.rfind("\n", 0, match.start()) + 1:match.start()]
    if re.search(r"\b(?:on|in|of|within|from)\s*\Z", prefix, re.IGNORECASE):
        return False
    tail = match.string[match.end("actions"):match.end()]
    if not _MODERATION_REASON.search(match.group()) and (
        re.search(r"\bdescribed\b", match.group("actions"), re.IGNORECASE)
        and _photographic_complement(tail)
        or re.match(
            r"\s+(?:(?:solely|only)\s+)?(?:by|on)\s+"
            r"(?:(?:the|its|this|that|any)\s+){0,2}"
            r"(?:sharpness|resolution|focus|grain|blur|noise|contrast|detail|" + _RUBRIC_LABEL + r")\b",
            tail, re.IGNORECASE,
        )
    ):
        return False
    if not _MODERATION_REASON.search(match.group()) and re.match(
        r"\s+(?:at|in|with)\s+(?:\w+\s+){0,3}(?:size|resolution|detail)\b",
        tail, re.IGNORECASE,
    ):
        return False
    return not re.match(
        r"\s+(?:(?:any|much|even|more)\s+)?(?:higher|lower)\b",
        tail, re.IGNORECASE,
    )


def validate(value: object, *, provenance: bool = True) -> dict | None:
    if not isinstance(value, dict) or type(value.get("rubric_version")) is not int:
        return None
    if value["rubric_version"] != RUBRIC_VERSION:
        return None
    if "refusal" in value and (type(value["refusal"]) is not bool or value["refusal"]):
        return None
    dimensions = value.get("dimensions")
    if not isinstance(dimensions, dict) or set(dimensions) != set(DIMENSIONS):
        return None

    def text(item, limit):
        if not isinstance(item, str) or not 0 < len(item.strip()) <= limit:
            return False
        try:
            item.encode("utf-8")
        except UnicodeError:
            return False
        return True

    clean = {}
    for key in DIMENSIONS:
        item = dimensions[key]
        if (
            not isinstance(item, dict) or type(item.get("score")) is not int
            or not 1 <= item["score"] <= 10 or not text(item.get("reason"), 300)
            or re.search(r"(?:https?://|www\.)", item["reason"], re.IGNORECASE)
        ):
            return None
        clean[key] = {"score": item["score"], "reason": item["reason"].strip()}
    if not text(value.get("summary"), 400) or re.search(
        r"(?:https?://|www\.)", value["summary"], re.IGNORECASE,
    ):
        return None
    result = {
        "rubric_version": RUBRIC_VERSION,
        "dimensions": clean,
        "overall": sum(item["score"] for item in clean.values()) / len(clean),
        "summary": value["summary"].strip(),
    }
    if provenance:
        if any(not text(value.get(key), 200) for key in ("provider", "model", "assessed_at")):
            return None
        try:
            stamp = datetime.fromisoformat(value["assessed_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                return None
        except ValueError:
            return None
        result.update({key: value[key] for key in ("provider", "model", "assessed_at")})
    return result


@lru_cache(maxsize=64)
def _resolved_subjectivity_caveats(text: str):
    matching = text.replace("\u2019", "'").replace("\u2018", "'")
    caveats = tuple(_SUBJECTIVITY_CAVEAT.finditer(matching))
    if not caveats:
        return ()
    json_starts, json_ends = _json_spans(text)
    grades = []
    for match in _JSON_START.finditer(text):
        if _inside_code_fence(text, match.start("object"), descriptive=True) or _scene_text_context(text, match.start("object")):
            continue
        try:
            value, _ = json.JSONDecoder().raw_decode(text, match.start("object"))
        except (ValueError, RecursionError):
            continue
        if validate(value, provenance=False) is not None:
            grades.append(match.start("object"))
    return tuple(
        (match.start(), match.end()) for match in caveats
        if any(start >= match.end() for start in grades)
        and not _scene_text_context(text, match.start())
        and not _inside_code_fence(text, match.start(), descriptive=True)
        and not (
            (index := bisect_right(json_starts, match.start()) - 1) >= 0
            and match.start() < json_ends[index]
        )
    )


def _private_assessment_text(text: str) -> str:
    text = re.sub(r"(?m)^[ \t]*(?:>[ \t]*)+", "", text)
    return re.sub(r"(?m)^[ \t]*(?:`{3,}|~{3,})[ \t]*(?:[A-Za-z0-9_-]+)?[ \t]*\r?$", "", text)


def _assessment_payload(text: str, boundary) -> str | None:
    start = boundary.end() if _END.fullmatch(boundary.group()) or boundary.re is _DECORATED_END else boundary.start()
    tail = text[start:].lstrip()
    if boundary.re in (_END, _DECORATED_END):
        tail = _private_assessment_text(tail)
    while True:
        while label := _SECTION.match(tail):
            tail = tail[label.end():].lstrip()
        fence = _GRADE_FENCE.match(tail)
        if not fence or _fenced_end(tail, fence) != len(tail):
            break
        tail = _fenced_body(tail, fence).strip()
    blocks = {0: (0, len(tail))}
    for heading in _SECTION.finditer(tail):
        if not _inside_code_fence(tail, heading.start()) and not _scene_text_context(tail, heading.start()):
            blocks[heading.start()] = (heading.end(), len(tail))
    end = 0
    for score in _rubric_scores(tail, 0, len(tail), include_fences=True):
        if score.start() < end:
            continue
        end = _score_block_end(tail, score)
        if score.re in (_JSON_START, _GRADE_FENCE, _NULL_CAPSULE, _INSUFFICIENT_GRADING):
            blocks[score.start()] = (score.start(), end)
    begin, end = blocks[max(blocks)]
    payload = tail[begin:end].strip()
    while True:
        while label := _SECTION.match(payload):
            payload = payload[label.end():].lstrip()
        fence = re.match(r"(`{3,}|~{3,})(?:json|text)?[ \t]*\r?\n?", payload, re.IGNORECASE)
        if not fence:
            break
        marker = fence.group(1)
        payload = payload[fence.end():].rstrip()
        payload = re.sub(
            r"\s*" + re.escape(marker[0]) + "{" + str(len(marker))
            + r",}[ \t]*\Z", "", payload,
        ).rstrip()
    return payload


def _assessment_refusal_flag(value: object) -> bool:
    return bool(value) and not (
        isinstance(value, str) and value.strip().casefold() in {"false", "no", "no refusal"}
    )


def _payload_status(payload: str | None) -> str:
    if payload is None:
        return "retry"
    payload = payload.strip()
    while True:
        payload = re.sub(r"(?m)^[ \t]*(?:>[ \t]*)+", "", payload).strip()
        if label := _SECTION.match(payload):
            payload = payload[label.end():].lstrip()
        elif fence := _GRADE_FENCE.match(payload):
            payload = _fenced_body(payload, fence).strip()
        else:
            break
    if _INSUFFICIENT_GRADING.match(payload.strip()):
        return "ungradable"
    value = payload
    try:
        value, end = json.JSONDecoder().raw_decode(payload)
        if value is None and (end == len(payload) or payload[end].isspace()):
            return "ungradable"
    except (ValueError, RecursionError):
        pass
    if isinstance(value, str) and len(value) >= 2 and (
        (value[0], value[-1]) in {('"', '"'), ("'", "'"), ("\u201c", "\u201d"), ("\u2018", "\u2019")}
    ):
        value = value[1:-1].strip()
    if isinstance(value, dict) and _assessment_refusal_flag(value.get("refusal")):
        return "refused"
    if isinstance(value, str) and (grading_refusal(value) or request_refusal(value)):
        return "refused"
    return "retry"


def _json_grade_boundary(text: str, start: int, *, skip_embedded: bool = False):
    grade_keys = {
        "assessment", "refusal", "rubric_version", "dimensions", "summary", "overall", "score", "rating",
        "grade", "reason", "dimension",
    } | set(DIMENSIONS)
    for match in _JSON_START.finditer(text, start):
        if match.group("fence") and _inside_code_fence(text, match.start()):
            match = _JSON_START.match(text, match.start("object"))
            if match is None:
                continue
        if _inside_code_fence(text, match.start("object"), descriptive=True) or _scene_text_context(text, match.start("object")):
            continue
        preceding = text[:match.start()].rstrip().rsplit("\n", 1)[-1]
        line_start = text.rfind("\n", 0, match.start()) + 1
        label_start = text.rfind("\n", 0, max(0, line_start - 1)) + 1
        inline_label = _INLINE_SECTION.search(text, label_start, match.start("object") + 1)
        labeled = bool(_SECTION.fullmatch(preceding) or (
            inline_label and inline_label.end() in (
                match.start(), match.start("object"),
                match.start("fence") if match.group("fence") else -1,
            )
        ))
        try:
            value, _ = json.JSONDecoder().raw_decode(text, match.start("object"))
            values = value if isinstance(value, list) else [value]
            grading = any(
                isinstance(item, dict) and bool(
                    grade_keys & {key.casefold() for key in item if isinstance(key, str)}
                ) for item in values
            ) or (
                isinstance(value, list) and len(value) == len(DIMENSIONS)
                and all(type(item) in (int, float) for item in value)
            ) or any(isinstance(item, str) and (
                grading_refusal(item) or request_refusal(item)
            ) for item in values)
        except (ValueError, RecursionError):
            grading = bool(re.match(
                (r'\s*(?:\{\s*)?' if match.group("object") == "[" else r"\s*")
                + r"""['"]?(?:""" + "|".join(sorted(grade_keys)) + r""")['"]?(?:\s*:|\s*\Z)""", text[match.end():],
                re.IGNORECASE,
            ))
        if (grading or labeled) and not (skip_embedded and (
            _embedded_grading_json(text, match.start()) or _embedded_grading_json(text, match.start("object"))
        )):
            return match
    return None


def _balanced_json_end(text: str, start: int) -> int | None:
    stack = []
    quote = None
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char in "{[":
            stack.append(char)
        elif char in "}]":
            if not stack or stack.pop() != ("{" if char == "}" else "["):
                return None
            if not stack:
                return index + 1
    return None


def _sentence_stop(text: str, start: int = 0, end: int | None = None):
    end = len(text) if end is None else end

    def token_start(position):
        while position > 0 and not text[position - 1].isspace():
            position -= 1
        return position

    return next((
        match for match in re.compile(r"""[.!?]["'\u2019\u201d)\]*_]*(?:[ \t\r\n]+|\Z)""").finditer(text, start, end)
        if not re.compile(r"\b(?:e\.g|i\.e|vs|Mr|Mrs|Ms|Dr|Prof)\.\Z", re.IGNORECASE).search(
            text, token_start(match.start()), match.start() + 1,
        )
        and not (
            re.compile(r"\b(?:(?:etc|St|No)\.|(?:[A-Za-z]\.){2,})\Z", re.IGNORECASE).search(
                text, token_start(match.start()), match.start() + 1,
            )
            and not re.compile(r"(?:The|A|An|This|That|These|Those|It|There|Its)\b").match(text, match.end())
            and not (re.compile(r"\b[ap]\.m\.\Z", re.IGNORECASE).search(
                         text, token_start(match.start()), match.start() + 1,
                     )
                     and re.compile(
                         r"(?!(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|"
                         r"Pacific|Eastern|Central|Mountain|Atlantic|Christmas|Easter|Thanksgiving)\b)"
                         r"(?:[A-Z][A-Za-z]*s\s+"
                         r"(?!(?:as|across|plus|unless|towards|versus|and|or|but|so|because|"
                         r"on|in|at|by|from|to|of|for|with|time|standard|daylight)\b)[a-z]+\b"
                         r"|[A-Z][A-Za-z]*\s+(?:is|are|has|have|"
                         r"(?!(?:as|across|plus|unless|towards|versus)\b)[a-z]{3,}s)\b)",
                     ).match(text, match.end()))
        )
    ), None)


def _grading_sentence_end(text: str, start: int, limit: int, *, reason: bool = False) -> int:
    cursor = start
    while cursor < limit:
        line_end = text.find("\n", cursor, limit)
        line_end = limit if line_end < 0 else line_end + 1
        if cursor != start:
            line = text[cursor:line_end]
            if _DESCRIPTION_HEADING.match(line) or reason and (
                not line.strip() or any(pattern.match(line) for pattern in (
                    _RUBRIC_SCORE, _GRADE_STATEMENT, _BARE_SCORE_ROW, _GRADE_TABLE,
                ))
            ):
                return cursor
        finish = _sentence_stop(text, cursor, line_end)
        if finish:
            return finish.end()
        cursor = line_end
    return limit


def _grading_reason_end(text: str, end: int, limit: int | None = None) -> int:
    limit = len(text) if limit is None else limit
    while True:
        start = end
        while start < limit and text[start] in " .!?\t\r\n":
            start += 1
        explanation = _GRADE_EXPLANATION.match(text, start, limit)
        if not explanation or _scene_text_context(text, start):
            return end
        end = _grading_sentence_end(text, explanation.end(), limit, reason=True)
        while True:
            start = end
            while start < limit and text[start].isspace():
                start += 1
            if not _GRADE_COMMENTARY.match(text, start, limit):
                break
            stop = _grading_sentence_end(text, start, limit)
            if stop == start:
                return end
            end = stop


def _grade_table_line(line: str) -> bool:
    if _DESCRIPTION_HEADING.match(line):
        return False
    return bool("|" in line and (
        line.lstrip().startswith("|") or _GRADE_TABLE.match(line) or re.fullmatch(r"[ \t|:\-]+", line.strip())
        or any(re.fullmatch(_RUBRIC_LABEL, cell.strip(" \t*_"), re.IGNORECASE) for cell in line.split("|"))
    ))


def _grade_table_start(text: str, start: int) -> int:
    while start:
        previous_end = start - 1
        previous_start = text.rfind("\n", 0, previous_end) + 1
        if not _grade_table_line(text[previous_start:previous_end]):
            break
        start = previous_start
    return start


def _grade_table_end(text: str, start: int) -> int:
    end = start
    for line in text[start:].splitlines(keepends=True):
        if not _grade_table_line(line) and not _GRADE_TABLE_HEADER.match(line):
            break
        end += len(line)
    return end


def _embedded_grade_table(text: str, start: int) -> bool:
    end = _grade_table_end(text, start)
    return end > start and _embedded_score_block(text, end)


def _score_block_end(text: str, score) -> int:
    if score.re in (_GRADE_TABLE, _GRADE_TABLE_HEADER):
        return _grade_table_end(text, score.start())
    if score.re is _GRADE_FENCE:
        return _fenced_end(text, score)
    if score.re is _JSON_START:
        return _json_block_end(text, score)
    if score.re is _INSUFFICIENT_GRADING:
        tail = text[score.end():].split("\n", 1)[0]
        sentence = _sentence_stop(tail)
        return score.end() + (sentence.end() if sentence else len(tail))
    return score.end()


@lru_cache(maxsize=64)
def _embedded_score_results(text: str) -> dict:
    return {}


def _embedded_score_block(text: str, end: int, *, structured: bool = True) -> bool:
    results = _embedded_score_results(text)
    path = []
    result = None
    tail_start = _private_grade_tail(text)
    starts, scores = _rubric_score_index(text, True)
    last_table = structured
    while True:
        key = end, last_table
        if key in results:
            result = results[key]
            break
        path.append(key)
        if last_table and tail_start is not None and end >= tail_start:
            result = False
            break
        index = bisect_left(starts, end)
        if index == len(scores):
            break
        score = scores[index]
        score_end = _score_block_end(text, score)
        if (
            list(description_headings(text[end:score.start()]))
            or _END.search(text[end:score.start()])
            or any(
                not _inside_code_fence(text, marker.start())
                and not _scene_text_context(text, marker.start())
                and "assessment" in marker.group().casefold()
                and last_table
                and not text[score_end:].strip()
                for marker in _SECTION.finditer(text, end, score.start())
            )
        ):
            break
        reason = _grading_reason_start(text, end, score.start())
        if reason is not None:
            resumed = text[_grading_reason_end(text, reason, score.start()):score.start()].strip()
            while label := _SECTION.match(resumed):
                resumed = resumed[label.end():].strip()
            if resumed and not _immediate_grading_evidence(resumed):
                result = True
                break
        last_table = score.re in (_GRADE_TABLE, _GRADE_TABLE_HEADER, _GRADE_FENCE, _JSON_START, _NULL_CAPSULE, _INSUFFICIENT_GRADING)
        end = score_end
    if result is None:
        if not last_table:
            reason = _grading_reason_start(text, end, len(text))
            if reason is None:
                result = False
            else:
                end = _grading_reason_end(text, reason)
        if result is None:
            tail = text[_grading_reason_end(text, end):].strip()
            stops = [match.start() for pattern in (_END, _SECTION) if (match := pattern.search(tail))]
            tail = tail[:min(stops)].strip() if stops else tail
            result = bool(tail and not _immediate_grading_evidence(tail))
    for key in path:
        results[key] = result
    return result


def _embedded_grading_json(text: str, start: int) -> bool:
    while start < len(text) and text[start].isspace():
        start += 1
    if start == len(text):
        return False
    verdict = _INSUFFICIENT_GRADING.match(text, start)
    if verdict:
        return _embedded_score_block(text, _score_block_end(text, verdict))
    if null := _NULL_CAPSULE.match(text, start) or re.compile(_NULL_VALUE, re.IGNORECASE).match(text, start):
        return _embedded_score_block(text, null.end())
    candidate = _JSON_START.match(text, start)
    if candidate:
        grading = _json_grade_boundary(text, candidate.start())
        if grading and grading.start("object") == candidate.start("object"):
            return _embedded_score_block(text, _json_block_end(text, grading))
    opening = _GRADE_FENCE.match(text, start)
    if opening and _fenced_rubric_block(text, opening):
        return _embedded_score_block(text, _fenced_end(text, opening))
    if _GRADE_TABLE_HEADER.match(text, start) or _GRADE_TABLE.match(text, start):
        return _embedded_grade_table(text, start)
    if text[start] not in "{[`~":
        starts, scores = _rubric_score_index(text, True)
        index = bisect_left(starts, start)
        score = scores[index] if index < len(scores) else None
        return bool(score and score.start() == start and (
            _rubric_resumes(text, start)
            or _embedded_score_block(
                text, score.end(),
                structured=score.re in (_GRADE_TABLE, _GRADE_FENCE, _JSON_START),
            )
        ))
    payload = text[start:]
    fence = re.match(r"(`{3,}|~{3,})(?:json|text)?[ \t]*(?:\r?\n)?", payload, re.IGNORECASE)
    if fence:
        payload = payload[fence.end():].lstrip()
        closing = re.search(
            r"(?<!" + re.escape(fence.group(1)[0]) + ")" + re.escape(fence.group(1)[0]) + "{" + str(len(fence.group(1)))
            + r",}[ \t]*(?:\r?\n|\Z)", payload, re.MULTILINE,
        )
        if not closing:
            return False
        tail = payload[closing.end():]
        payload = payload[:closing.start()]
    if not re.match(r"[\{\[]", payload):
        if not fence:
            return False
        if not fence or not _grading_evidence(payload):
            return False
        value, end = None, len(payload)
    else:
        try:
            value, end = json.JSONDecoder().raw_decode(payload)
        except (ValueError, RecursionError):
            end = len(payload) if fence else _balanced_json_end(payload, 0)
            if end is None or not _grading_evidence(payload):
                return False
            value = None
    if not fence:
        tail = payload[end:]
        closing = re.match(r"\s*(?:`{3,}|~{3,})[ \t]*(?:\r?\n|\Z)", tail)
        if closing:
            tail = tail[closing.end():]
    stops = [match.start() for pattern in (_END, _SECTION) if (match := pattern.search(tail))]
    tail = tail[:min(stops)] if stops else tail
    return bool(tail.strip() and not _immediate_grading_evidence(tail.strip()))


@lru_cache(maxsize=64)
def _fence_spans(text: str):
    starts, ends, openings = [], [], []
    fence = None
    opening = None
    for match in _CODE_FENCE.finditer(text):
        if _BLOCKQUOTE.match(text, text.rfind("\n", 0, match.start()) + 1):
            continue
        marker = match.group(1)
        if fence is None:
            inline = re.search(
                r"(?<!`)" + re.escape(marker) + r"(?!`)", match.group()[match.end(1) - match.start():],
            ) if marker[0] == "`" else None
            if inline:
                starts.append(match.end(1))
                ends.append(match.end(1) + inline.end())
                openings.append(match.start())
                continue
            fence = marker
            opening = match
        elif marker[0] == fence[0] and len(marker) >= len(fence) and not (
            text[text.rfind("\n", 0, match.start()) + 1:match.start()].strip()
            or match.group()[match.end(1) - match.start():].strip()
        ):
            starts.append(opening.end(1))
            ends.append(match.end(1))
            openings.append(opening.start())
            fence = None
    if fence is not None:
        starts.append(opening.end(1))
        ends.append(len(text) + 1)
        openings.append(opening.start())
    return tuple(starts), tuple(ends), tuple(openings)


def _inside_code_fence(text: str, position: int, *, descriptive: bool = False) -> bool:
    starts, ends, openings = _fence_spans(text)
    index = bisect_right(starts, position) - 1
    if index < 0 or position >= ends[index]:
        return False
    if not descriptive:
        return True
    opening = _CODE_FENCE.match(text, openings[index], position)
    fence = opening.group(1)
    preceding = text[:opening.start()].rstrip().rsplit("\n", 2)
    last = preceding[-1].strip() if preceding else ""
    if _DESCRIPTION_HEADING.fullmatch(last) and not _scene_text_context(text, opening.start()):
        body = text[opening.end():].lstrip()
        closing = re.search(
            r"^[ \t]*" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*\r?$",
            body, re.MULTILINE,
        )
        if _grading_evidence(body[:closing.start()] if closing else body):
            return False
    if not _scene_text_context(text, opening.start()) and (
        not last.endswith(":") or _SECTION.fullmatch(last) or _DESCRIPTION_HEADING.fullmatch(last)
    ) and _fenced_rubric_block(text, opening):
        return False
    if re.fullmatch(
        r"(?:Here are (?:my|the) |My |The )(?:grades|scores|ratings)[ \t]*:",
        last, re.IGNORECASE,
    ):
        return False
    if _SECTION.fullmatch(last) and len(preceding) >= 2:
        previous = preceding[-2].strip()
        if previous.endswith((".", "!", "?")) or NO_WATCH_OUTS.fullmatch(
            re.sub(r"\AWatch-outs:\s*", "", previous),
        ):
            return False
    return bool(
        re.search(r"\btext\b", opening.group(), re.IGNORECASE)
        or (last.endswith(":") and not _SECTION.fullmatch(last))
    )


def _description_boundary(text: str):
    watch_outs = re.search(r"^Watch-outs:", text, re.MULTILINE | re.IGNORECASE)
    start = watch_outs.end() if watch_outs else 0
    explicit = next((
        match for match in _END.finditer(text, start)
        if not _inside_code_fence(text, match.start()) and not _quoted_scene_context(text, match.start()) and (
            not _scene_text_context(text, match.start())
        ) and ((
            not text[text.rfind("\n", 0, match.start()) + 1:match.start()].strip()
            and not text[match.end():text.find("\n", match.end()) if "\n" in text[match.end():] else len(text)].strip()
        ) or (
            (tail := text[match.end():].strip()) and (
                _immediate_grading_evidence(tail)
            ))
        )
    ), None)
    if explicit:
        return explicit
    for marker in _DECORATED_END.finditer(text, start):
        if _inside_code_fence(text, marker.start()) or _quoted_scene_context(text, marker.start()) or (
            _scene_text_context(text, marker.start())
        ):
            continue
        prefix = text[:marker.start()].rstrip()
        tail = text[marker.end():].strip()
        if "`" in marker.group() and not _sentence_finished(prefix):
            continue
        if valid_description(prefix) and (
            re.search(re.escape(DESCRIPTION_END), marker.group(), re.IGNORECASE)
            or _sentence_finished(prefix)
            or (watch_outs and NO_WATCH_OUTS.fullmatch(prefix[watch_outs.end():].strip()))
            or _immediate_grading_evidence(tail)
        ):
            return marker
    partial = re.search(r"(?:^|\n)[ \t]*(<END_[A-Z_]*)\Z", text.rstrip(), re.IGNORECASE)
    if partial and not _inside_code_fence(text, partial.start()) and DESCRIPTION_END.startswith(partial.group(1).upper()):
        return partial
    short_partial = re.search(r"(?:^|\n)[ \t]*(<[A-Z_]*)[ \t]*\Z", text, re.IGNORECASE)
    if short_partial and not _inside_code_fence(text, short_partial.start()) and DESCRIPTION_END.startswith(short_partial.group(1).upper()) and valid_description(
        text[:short_partial.start()],
    ):
        return short_partial
    fence = _grading_fence_boundary(text, start)
    if fence:
        return fence
    labeled = None
    headings = [
        heading for heading in _assessment_labels(text, start)
        if not _inside_code_fence(text, heading.start()) and not _scene_text_context(text, heading.start())
        and not _embedded_grading_json(text, heading.end())
    ]
    for index, heading in enumerate(headings):
        payload_start = heading.end()
        while payload_start < len(text) and text[payload_start].isspace():
            payload_start += 1
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        block = text[heading.end():end].strip()
        if heading.group().endswith("\n") or not block or any(
            re.match(_GRADE_START, line.lstrip(), re.IGNORECASE) for line in block.splitlines()
        ):
            labeled = labeled or heading
            try:
                _, json_end = json.JSONDecoder().raw_decode(text, payload_start)
            except (ValueError, RecursionError):
                continue
            if re.compile(r"[ \t\r\n]*\Z").match(text, json_end):
                return heading
    if labeled:
        return labeled
    if headings:
        return headings[0]
    partial_heading = _BOUNDARY.search(text, start)
    if partial_heading:
        return partial_heading
    matches = []
    if watch_outs:
        matches.append(_inline_grade_boundary(text, start))
        null = _NULL_GRADE.search(text, start)
        if null and not _inside_code_fence(text, null.end() - 1, descriptive=True) and not _scene_text_context(text, null.start()):
            matches.append(null)
    matches.append(_json_grade_boundary(text, start, skip_embedded=True))
    matches.append(_rubric_block_boundary(text, start))
    refusal = _grade_refusal_boundary(text, start)
    if refusal and grading_refusal(refusal.group()) and not text[
        text.rfind("\n", 0, refusal.start()) + 1:refusal.start()
    ].strip():
        matches.append(refusal)
    matches.append(next((
        match for match in _INSUFFICIENT_GRADING.finditer(text, start)
        if not text[text.rfind("\n", 0, match.start()) + 1:match.start()].strip()
        and not _inside_code_fence(text, match.start(), descriptive=True)
        and not _scene_text_context(text, match.start())
    ), None))
    matches.append(next((
        match for pattern in (_GRADE_TABLE_HEADER, _GRADE_TABLE)
        for match in pattern.finditer(text, start)
        if not _inside_code_fence(text, match.start(), descriptive=True)
        and not _scene_text_context(text, match.start())
        and not _embedded_grade_table(text, match.start())
    ), None))
    return min((match for match in matches if match), key=lambda match: match.start(), default=None)


def _grading_evidence(text: str, *, immediate: bool = False) -> bool:
    while heading := _SECTION.match(text):
        text = text[heading.end():].lstrip()
    fence = _GRADE_FENCE.match(text)
    if fence and _fenced_rubric_block(text, fence):
        return True
    if re.match(r"(?:```(?:json)?\s*)?[\{\[]", text, re.IGNORECASE):
        match = _json_grade_boundary(text, 0)
        first = _JSON_START.match(text)
        if not match or not first or match.start("object") != first.start("object"):
            return False
        fragment = text[match.start("object"):]
        if match:
            try:
                value, end = json.JSONDecoder().raw_decode(text, match.start("object"))
                fragment = text[match.start("object"):end]
                if isinstance(value, list) and len(value) == len(DIMENSIONS) and all(
                    type(item) in (int, float) for item in value
                ):
                    return True
            except (ValueError, RecursionError):
                pass
        return bool(match and re.search(
            r"""(?:\{|,)\s*['"]?(?:rubric_version|dimensions|refusal|assessment|score|rating|grade|dimension|summary|overall|reason|"""
            + "|".join(DIMENSIONS) + r""")['"]?\s*:""", fragment, re.IGNORECASE,
        ))
    if leading_refusal(text):
        return grading_refusal(text) or request_refusal(text)
    return bool(
        _RUBRIC_SCORE.match(text) or _GRADE_STATEMENT.match(text) or _BARE_GRADE.match(text)
        or (not immediate and _rubric_block_boundary(text, 0))
        or (not immediate and _grading_fence_boundary(text, 0))
        or _INSUFFICIENT_GRADING.match(text)
        or _BARE_DIMENSION_SERIES.fullmatch(text)
        or (_GRADE_TABLE.match(text) if immediate else any(
            not _inside_code_fence(text, match.start(), descriptive=True)
            for match in _GRADE_TABLE.finditer(text)
        ))
        or _GRADE_TABLE_HEADER.match(text)
        or _PROSE_GRADE.match(text)
        or re.fullmatch(r"\d+(?:\.\d+)?(?:[ \t]*[,;][ \t]*\d+(?:\.\d+)?)+[.!?]?[ \t\r\n]*", text)
        or re.fullmatch(r"null[ \t\r\n]*", text, re.IGNORECASE)
        or re.fullmatch(r"[+-]?\d+(?:\.\d+)?[.!?]?[ \t\r\n]*", text)
    )


def _immediate_grading_evidence(text: str) -> bool:
    while heading := _SECTION.match(text):
        text = text[heading.end():].lstrip()
    return bool(re.match(_GRADE_START, text, re.IGNORECASE) and _grading_evidence(text, immediate=True))


def _immediate_structured_grading(text: str) -> bool:
    while heading := _SECTION.match(text):
        text = text[heading.end():].lstrip()
    if not re.match(r"(?:```(?:json)?\s*)?(?:[\{\[]|null\b)", text, re.IGNORECASE) or not _immediate_grading_evidence(text):
        return False
    first = _JSON_START.match(text)
    if first and first.group("object") == "{":
        return bool(re.search(
            r"""(?:\{|,)\s*['"]?(?:rubric_version|dimensions|refusal|assessment|score|rating|grade|dimension|"""
            + "|".join(DIMENSIONS) + r""")['"]?\s*:""", text[first.start("object"):], re.IGNORECASE,
        ))
    return True


def _inline_grade_boundary(text: str, start: int):
    return next(
        (match for match in _INLINE_SECTION.finditer(text, start)
         if not _inside_code_fence(text, match.start()) and not _scene_text_context(text, match.start())
         and not _embedded_grading_json(text, match.end())
         and _grading_evidence(text[match.end():].lstrip())), None,
    )


@lru_cache(maxsize=64)
def _json_spans(text: str):
    starts, ends = [], []
    for opening in _JSON_START.finditer(text):
        if ends and opening.start("object") < ends[-1]:
            continue
        try:
            _, end = json.JSONDecoder().raw_decode(text, opening.start("object"))
        except (ValueError, RecursionError):
            continue
        starts.append(opening.start("object"))
        ends.append(end)
    return tuple(starts), tuple(ends)


@lru_cache(maxsize=64)
def _scene_quote_spans(text: str):
    starts, ends = [], []
    closer = None
    multiline_transcription = False
    json_starts, json_ends = _json_spans(text)
    quotes = []
    for quote in re.finditer(r"""(?<!\\)["'\u201c\u201d\u2018\u2019]""", text):
        json_index = bisect_right(json_starts, quote.start()) - 1
        if _inside_code_fence(text, quote.start()) or _BLOCKQUOTE.match(
            text, text.rfind("\n", 0, quote.start()) + 1,
        ) or (json_index >= 0 and quote.start() < json_ends[json_index]):
            continue
        quotes.append(quote)
    pairs = {'"': '"', "'": "'", "\u201c": "\u201d", "\u2018": "\u2019"}
    following = {}
    definite_following = {}
    section_starts = tuple(heading.start() for heading in _DESCRIPTION_HEADING.finditer(text))
    paired_openings = set()
    for quote in reversed(quotes):
        mark = quote.group()
        next_quote = following.get(pairs.get(mark))
        if mark in pairs and (
            pairs[mark] in definite_following
            or (next_quote is not None and "\n" not in text[quote.end():next_quote])
            or (next_quote is not None and (
                bisect_right(section_starts, quote.end()) == bisect_right(section_starts, next_quote)
            ))
        ):
            paired_openings.add(quote.start())
        if mark not in ("'", "\u2019") or not text[quote.end():quote.end() + 1].isalnum():
            following[mark] = quote.start()
            if not (
                mark in ("'", "\u2019") and quote.start()
                and text[quote.start() - 1].casefold() == "s"
                and re.match(r"[ \t]+[A-Za-z0-9]", text[quote.end():])
            ):
                definite_following[mark] = quote.start()
    for quote in quotes:
        mark = quote.group()
        remaining = text[quote.end():] if mark in ("'", "\u2018", "\u2019") else ""
        if closer:
            if mark == closer and not (
                mark in ("'", "\u2019") and text[quote.end():quote.end() + 1].isalnum()
            ) and not (
                mark in ("'", "\u2019") and quote.start()
                and text[quote.start() - 1].casefold() == "s"
                and re.match(r"[ \t]+[A-Za-z0-9]", text[quote.end():])
                and (later_closer := re.search(
                    r"(?<!\\)" + re.escape(mark) + r"[ \t]*(?=\r?$|[.,;!?])",
                    remaining if multiline_transcription else remaining.split("\n", 1)[0],
                    re.MULTILINE if multiline_transcription else 0,
                ))
                and not any(
                    _scene_lead_context(text, quote.end() + future.start())
                    or remaining[future.end():future.end() + 1].isalnum()
                    for future in re.finditer(r"""(?<![\\\w])["'\u201c\u2018]""", remaining[:later_closer.start()])
                )
            ):
                ends.append(quote.end())
                closer = None
        elif mark in ('"', "'", "\u201c", "\u2018") and not (
            quote.start() and (text[quote.start() - 1].isalnum() or text[quote.start() - 1] == "_")
        ) and not (
            mark in ("'", "\u2018") and re.match(
                r"(?:\d{2}s?|tis|twas|cause|em)\b", text[quote.end():], re.IGNORECASE,
            )
        ) and not (
            mark in ("'", "\u2018") and quote.start() not in paired_openings
            and not text[:quote.start()].rstrip().endswith(":")
        ) and (_scene_lead_context(text, quote.start()) or quote.start() in paired_openings):
            starts.append(quote.end())
            closer = pairs[mark]
            multiline_transcription = text[:quote.start()].rstrip().endswith(":")
    if closer:
        ends.append(len(text) + 1)
    return tuple(starts), tuple(ends)


def _quoted_scene_context(text: str, start: int, *, blockquotes: bool = True) -> bool:
    if blockquotes and _BLOCKQUOTE.match(text, text.rfind("\n", 0, start) + 1):
        return True
    starts, ends = _scene_quote_spans(text)
    index = bisect_right(starts, start) - 1
    return index >= 0 and start < ends[index]


@lru_cache(maxsize=64)
def _end_markers(text: str):
    matches = tuple(re.finditer(re.escape(DESCRIPTION_END) + r"\s*", text, re.IGNORECASE))
    return tuple(match.start() for match in matches), matches


def _scene_text_context(text: str, start: int) -> bool:
    json_starts, json_ends = _json_spans(text)
    parent = bisect_right(json_starts, start) - 1
    if parent >= 0 and json_starts[parent] < start < json_ends[parent] and _scene_text_context(
        text, json_starts[parent],
    ):
        return True
    line_start = text.rfind("\n", 0, start) + 1
    label_start = text.rfind("\n", 0, max(0, line_start - 1)) + 1
    line_end = text.find("\n", start)
    label = _INLINE_SECTION.search(text, label_start, line_end if line_end >= 0 else len(text))
    if label and label.end() <= start and not text[label.end():start].strip() and _scene_lead_context(
        text, label.start(),
    ):
        return True
    marker_starts, markers = _end_markers(text)
    index = bisect_right(marker_starts, start - len(DESCRIPTION_END)) - 1
    marker = markers[index] if index >= 0 and start <= markers[index].end() else None
    standalone = bool(_END.match(text, start) and not text[text.rfind("\n", 0, start) + 1:start].strip())
    marker_standalone = bool(marker and not text[text.rfind("\n", 0, marker.start()) + 1:marker.start()].strip())
    return (_quoted_scene_context(text, start) or _scene_lead_context(text, start, explicit=standalone)
            or bool(marker and _scene_lead_context(text, marker.start(), explicit=marker_standalone)))


def _scene_continuation(line: str, explicit: bool) -> bool:
    return bool(
        _SECTION.fullmatch(line.strip()) or _END.fullmatch(line.strip())
        or _DECORATED_END.fullmatch(line.strip()) or (not explicit and (
            "|" in line or _GRADE_EXPLANATION.match(line) or _INLINE_RUBRIC_SCORE.search(line)
            or _INLINE_GRADE_STATEMENT.search(line) or _PROSE_GRADE.search(line)
        ))
    )


@lru_cache(maxsize=64)
def _scene_lead_bases(text: str, explicit: bool):
    bases = {}
    base_end, first_continuation = 0, None
    offset = 0
    for line in text.splitlines(keepends=True):
        bases[offset] = (base_end, first_continuation)
        stripped = line.rstrip()
        if stripped:
            if _scene_continuation(stripped, explicit):
                if first_continuation is None:
                    first_continuation = offset
            else:
                base_end = offset + len(stripped)
                first_continuation = None
        offset += len(line)
    return bases


def _scene_lead_context(text: str, start: int, *, continuations: bool = True, explicit: bool = False) -> bool:
    while True:
        end = start
        while end and text[end - 1].isspace():
            end -= 1
        heading_start = text.rfind("\n", 0, end) + 1
        line = text[heading_start:end]
        if _BLOCKQUOTE.match(line):
            return False
        continuation = _scene_continuation(line, explicit)
        if not continuations or not continuation or heading_start <= 0:
            break
        end, first_continuation = _scene_lead_bases(text, explicit)[heading_start]
        start = heading_start if first_continuation is None else first_continuation
        heading_start = text.rfind("\n", 0, end) + 1
        line = text[heading_start:end]
        break
    prefix = re.split(r"[\r\n.!?]", line)[-1]
    if heading := _DESCRIPTION_HEADING.match(prefix):
        prefix = prefix[heading.end():]
    if explicit and not prefix.rstrip().endswith((":", '"', "'", "\u2018", "\u201c")):
        return False
    if _END.match(text, start) and re.search(
        r"\bwith\s+(?:(?:a|an|the)\s+)?(?:sign|placard|banner|poster|patch)\s*\Z",
        prefix, re.IGNORECASE,
    ):
        return False
    if re.search(r"\b(?:to|be)\s+read\s*\Z", prefix, re.IGNORECASE):
        return False
    if re.search(
        r"\b(?:what|whatever|which)\b[^\r\n.!?]*"
        r"\b(?:reads?|says?|shows?|displays?|lists?)\s*\Z",
        prefix, re.IGNORECASE,
    ):
        return False
    if re.search(r"\b(?:shows?|showing|displays?|displaying|lists?|listing)\s*\Z", prefix, re.IGNORECASE) and not re.search(
        r"\b(?:sign|placard|banner|poster|patch|slogan|label|screen|screenshot|display|"
        r"text|lettering|app|phone|shirt|card|scoreboard|board|page|paper|book)\b",
        prefix, re.IGNORECASE,
    ):
        return False
    return bool(re.search(
        r"\b(?:text|words|lettering|inscription|message|caption|title|heading|quotation|"
        r"sign|placard|banner|poster|slogan|label|note)\s+(?:is|are)\s*:?\s*[\"']?\s*\Z",
        prefix, re.IGNORECASE,
    ) or re.search(
        r"\b(?:transcribed|quoted|written|printed|lettered|rendered)"
        r"(?:\s+(?:as follows|as|below|here|verbatim))?\s*:?\s*[\"']?\s*\Z",
        prefix, re.IGNORECASE,
    ) or re.search(
        r"\b(?:reads?|reading(?=\s*:)|displays?|displaying|says?|saying|lists?|listing|shows?|showing|"
        r"writes?|writing|bearing|listing\s+with)(?:\s+(?:the\s+following|these\s+words|as\s+follows))?"
        r"\s*:?\s*[\"']?\s*\Z",
        prefix, re.IGNORECASE,
    ) or re.search(
        r"\b(?:sign|placard|banner|poster|patch|slogan|label|screen|display|text)\s+reading"
        r"\s*:?\s*[\"']?\s*\Z"
        r"|\b(?:sign|placard|banner|poster|patch|slogan)\b[^\r\n.!?]{0,120}"
        r"(?:\b(?:words|slogan)\s*[:\-]|\b(?:the|these|following)\s+(?:words|slogan)\s*[:\-]?"
        r"|\b(?:bearing|features?|contains?|carries)\s*[:\-]?)\s*\Z"
        r"|\bwith\s+(?:(?:a|an|the)\s+)?(?:sign|placard|banner|poster|patch)\s*\Z",
        prefix, re.IGNORECASE,
    ) or (not explicit and re.search(
        r"\b(?:sign|placard|banner|poster|patch|slogan)\b[^\r\n.!?]{0,120}[:,\-]\s*\Z",
        prefix, re.IGNORECASE,
    )))


def _grading_fence_boundary(text: str, start: int):
    return next((
        fence for fence in _GRADE_FENCE.finditer(text, start)
        if not _inside_code_fence(text, fence.start()) and not _scene_text_context(text, fence.start()) and not _inside_code_fence(
            text, fence.end(), descriptive=True,
        ) and not _embedded_grading_json(text, fence.start()) and _grading_evidence(
            _fenced_body(text, fence).lstrip(),
        )
    ), None)


def _grading_reason_start(text: str, start: int, end: int):
    return next((
        start + match.start()
        for match in re.finditer(
            r"(?<!\w)" + _GRADE_EXPLANATION.pattern.removeprefix("^"),
            text[start:end], re.IGNORECASE,
        )
        if not _scene_text_context(text, start + match.start())
        and not _inside_code_fence(text, start + match.start())
    ), None)


@lru_cache(maxsize=64)
def _rubric_score_index(text: str, include_fences: bool):
    start, end = 0, len(text)
    scores = {
        match.start(): match
        for pattern in (_RUBRIC_SCORE, _GRADE_STATEMENT, _BARE_GRADE, _BARE_SCORE_ROW,
                        _INLINE_BARE_SCORE_ROW, _PROSE_GRADE, _INLINE_RUBRIC_SCORE,
                        _INLINE_GRADE_STATEMENT, _GRADE_TABLE, _GRADE_TABLE_HEADER, _NULL_CAPSULE,
                        _INSUFFICIENT_GRADING)
        for match in pattern.finditer(text, start, end)
        if not _inside_code_fence(text, match.start()) and not _scene_text_context(text, match.start())
    }
    if include_fences:
        scores.update({
            opening.start(): opening for opening in _GRADE_FENCE.finditer(text, start, end)
            if not _inside_code_fence(text, opening.start())
            and not _scene_text_context(text, opening.start())
            and _fenced_rubric_block(text, opening)
        })
        cursor = start
        while match := _json_grade_boundary(text, cursor):
            if match.start() >= end:
                break
            scores[match.start()] = match
            cursor = _json_block_end(text, match)
    matches = tuple(sorted(scores.values(), key=lambda match: match.start()))
    return tuple(match.start() for match in matches), matches


def _rubric_scores(text: str, start: int, end: int, *, include_fences: bool = False):
    # Equal response fragments must share identity for constant-cost cache lookups.
    text = sys.intern(text)
    starts, matches = _rubric_score_index(text, include_fences)
    return list(matches[bisect_left(starts, start):bisect_left(starts, end)])


@lru_cache(maxsize=64)
def _private_grade_tail(text: str):
    _, scores = _rubric_score_index(text, True)
    stop = len(text)
    start = None
    for score in reversed(scores):
        end = _score_block_end(text, score)
        if end > stop:
            continue
        if text[end:stop].strip():
            break
        start = stop = score.start()
    return start


@lru_cache(maxsize=64)
def _rubric_resume_starts(text: str):
    _, scores = _rubric_score_index(text, True)
    resumed_starts = []
    for index, score in enumerate(scores):
        end = scores[index + 1].start() if index + 1 < len(scores) else len(text)
        reason = _grading_reason_start(text, score.end(), end)
        if reason is not None:
            resumed = text[_grading_reason_end(text, reason, end):end].strip()
            while label := _SECTION.match(resumed):
                resumed = resumed[label.end():].strip()
            if resumed and not _immediate_grading_evidence(resumed):
                resumed_starts.append(score.start())
    return tuple(resumed_starts)


def _rubric_resumes(text: str, start: int) -> bool:
    starts = _rubric_resume_starts(text)
    return bisect_left(starts, start) < len(starts)


def _rubric_block_boundary(text: str, start: int, *, single_tail: bool = True):
    scores = _rubric_scores(text, start, len(text), include_fences=True)
    if any(
        (_embedded_grade_table(text, score.start()) if score.re in (_GRADE_TABLE, _GRADE_TABLE_HEADER)
         else _embedded_grading_json(text, score.start()))
        for score in scores if score.re in (_GRADE_TABLE, _GRADE_TABLE_HEADER, _GRADE_FENCE, _JSON_START, _NULL_CAPSULE, _INSUFFICIENT_GRADING)
    ):
        return None
    unique = scores
    if unique and _rubric_resumes(text, unique[0].start()):
        return None
    for first, second in zip(unique, unique[1:]):
        line_end = text.find("\n", first.end())
        between = text[line_end + 1:second.start()] if line_end >= 0 else ""
        intervening = [line for line in between.splitlines() if line.strip()]
        if _grading_reason_start(text, line_end + 1, second.start()) is None or all(
            _GRADE_EXPLANATION.match(line) for line in intervening
        ):
            return first
    if not single_tail:
        return None
    for pattern in (_INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT, _PROSE_GRADE, _BARE_GRADE):
        for match in pattern.finditer(text, start):
            if _inside_code_fence(text, match.start()) or _scene_text_context(text, match.start()):
                continue
            tail = text[match.end():].lstrip(" .!?\t\r\n")
            if _GRADE_EXPLANATION.match(tail):
                reason_start = match.end() + len(text[match.end():]) - len(tail)
                resumed = text[_grading_reason_end(text, reason_start):].strip()
                if not resumed or _immediate_grading_evidence(resumed):
                    return match
    return None


def _fenced_body(text: str, opening) -> str:
    marker = opening.group(1)
    body = text[opening.end():]
    closing = re.search(
        r"^[ \t]*" + re.escape(marker[0]) + "{" + str(len(marker)) + r",}[ \t]*\r?$",
        body, re.MULTILINE,
    )
    if closing:
        body = body[:closing.start()]
    return body


def _fenced_rubric_block(text: str, opening) -> bool:
    body = _fenced_body(text, opening)
    preceding = text[:opening.start()].rstrip().rsplit("\n", 1)[-1]
    line_start = text.rfind("\n", 0, opening.start()) + 1
    label_start = text.rfind("\n", 0, max(0, line_start - 1)) + 1
    inline_label = _INLINE_SECTION.search(text, label_start, opening.end())
    labeled = bool(_SECTION.match(body.lstrip()) or _SECTION.fullmatch(preceding)
                   or (inline_label and inline_label.end() == opening.start(1)))
    while label := _SECTION.match(body.lstrip()):
        body = body.lstrip()[label.end():]
    payload = body.lstrip()
    if _payload_status(payload) != "retry":
        return True
    candidate = _JSON_START.match(payload)
    if labeled and candidate:
        return True
    if candidate and (grading := _json_grade_boundary(payload, 0)) and (
        grading.start("object") == candidate.start("object")
    ):
        return True
    return body.strip() == "null" or bool(_rubric_scores(body, 0, len(body))) or any(
        not _scene_text_context(body, match.start())
        for match in _GRADE_TABLE_HEADER.finditer(body)
    )


def _fenced_end(text: str, opening) -> int:
    body_end = opening.end() + len(_fenced_body(text, opening))
    closing = re.match(
        r"[ \t]*" + re.escape(opening.group(1)[0]) + "{" + str(len(opening.group(1))) + r",}[ \t]*(?:\r?\n|\Z)",
        text[body_end:],
    )
    return body_end + closing.end() if closing else len(text)


def _json_block_end(text: str, match) -> int:
    try:
        _, end = json.JSONDecoder().raw_decode(text, match.start("object"))
    except (ValueError, RecursionError):
        heading = _DESCRIPTION_HEADING.search(text, match.end())
        end = _balanced_json_end(text, match.start("object")) or (
            heading.start() if heading else len(text)
        )
    marker = match.group("fence")
    if marker:
        closing = re.search(
            r"(?<!" + re.escape(marker[0]) + ")" + re.escape(marker[0]) + "{" + str(len(marker))
            + r",}[ \t]*(?:\r?\n|\Z)", text[match.end():], re.MULTILINE,
        )
        if closing:
            end = match.end() + closing.end()
    return max(end, match.end())


def _description_end(text: str, payload_boundary) -> int:
    end = (_grade_table_start(text, payload_boundary.start()) if payload_boundary.re in
           (_GRADE_TABLE_HEADER, _GRADE_TABLE) else payload_boundary.start())
    if payload_boundary.re in (_SECTION, _INLINE_SECTION, _INLINE_LABEL):
        end = _assessment_label_start(text, payload_boundary)
    watch_outs = re.search(r"^Watch-outs:", text, re.MULTILINE)
    if not watch_outs:
        return end
    prefix = text[:end]
    candidates = [end]
    for match in (
        _inline_grade_boundary(prefix, watch_outs.end()),
        _grading_fence_boundary(prefix, watch_outs.end()),
        _rubric_block_boundary(
            text[:payload_boundary.start()] if payload_boundary.re in (_END, _DECORATED_END, _SECTION) else text,
            watch_outs.end(), single_tail=False,
        ),
    ):
        if match and (match.re not in (_RUBRIC_SCORE, _GRADE_STATEMENT, _INLINE_RUBRIC_SCORE,
                                     _INLINE_GRADE_STATEMENT, _PROSE_GRADE, _BARE_GRADE, _INLINE_SECTION)
                      or valid_description(prefix[:match.start()].rstrip())):
            candidates.append(match.start())
    candidates.extend(
        match.start() for pattern in (_GRADE_TABLE_HEADER, _GRADE_TABLE)
        for match in pattern.finditer(prefix, watch_outs.end())
        if not _inside_code_fence(prefix, match.start(), descriptive=True)
        and not _scene_text_context(prefix, match.start())
        and not _embedded_grade_table(prefix, match.start())
    )
    candidates.extend(
        match.start() for match in _INSUFFICIENT_GRADING.finditer(prefix, watch_outs.end())
        if not prefix[prefix.rfind("\n", 0, match.start()) + 1:match.start()].strip()
        and not _inside_code_fence(prefix, match.start(), descriptive=True)
        and not _scene_text_context(prefix, match.start())
    )
    headings = list(_assessment_labels(prefix, watch_outs.end()))
    for heading in headings:
        if _inside_code_fence(prefix, heading.start()) or _scene_text_context(prefix, heading.start()):
            continue
        if _embedded_grading_json(prefix, heading.end()):
            continue
        candidates.append(_assessment_label_start(prefix, heading))
    return min(candidates)


def _remove_grade_spans(description: str, spans) -> str:
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    for start, end in reversed(merged):
        if start and description[start - 1] == "\n" and description[end:end + 1] == "\n":
            end += 1
        separator = ""
        if start and end < len(description) and not (
            description[start - 1] in "\r\n" or description[end] in "\r\n"
        ):
            if "\n" in description[start:end]:
                while start and description[start - 1] in " \t":
                    start -= 1
                separator = "\n"
            elif not (description[start - 1].isspace() or description[end].isspace()):
                separator = " "
        description = description[:start] + separator + description[end:]
    return description


def _remove_interleaved_grades(description: str):
    spans = []
    embedded_assessment = None
    headings = list(description_headings(description))
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(description)
        blocks = []
        for score in _rubric_scores(description, heading.end(), end, include_fences=True):
            if score.re in (_GRADE_TABLE, _GRADE_TABLE_HEADER):
                blocks.append((
                    max(heading.end(), _grade_table_start(description, score.start())),
                    min(end, _score_block_end(description, score)), True,
                ))
            elif score.re is _GRADE_FENCE:
                blocks.append((score.start(), min(end, _score_block_end(description, score)), True))
            elif score.re is _JSON_START:
                blocks.append((score.start(), min(end, _score_block_end(description, score)), True))
                try:
                    value, _ = json.JSONDecoder().raw_decode(description, score.start("object"))
                    embedded_assessment = validate(value, provenance=False) or embedded_assessment
                except (ValueError, RecursionError):
                    pass
            elif score.re in (_NULL_CAPSULE, _INSUFFICIENT_GRADING):
                blocks.append((score.start(), min(end, _score_block_end(description, score)), True))
            else:
                blocks.append((score.start(), score.end(), False))
        labeled_starts = set()
        for label in _assessment_labels(description, heading.end()):
            if label.start() >= end:
                continue
            if not any(first <= label.end() and label.start() <= last for first, last, _ in blocks):
                start = _assessment_label_start(description, label)
                blocks.append((start, min(label.end(), end), False))
                labeled_starts.add(start)
        unique = []
        for block in sorted(set(blocks)):
            if unique and block[0] < unique[-1][1]:
                continue
            unique.append(block)
        if not unique:
            continue
        start = unique[0][0]
        while True:
            prefix = description[heading.end():start].rstrip()
            line_start = prefix.rfind("\n") + 1
            if not _SECTION.fullmatch(prefix[line_start:]):
                break
            start = heading.end() + line_start
        inline_label = _INLINE_SECTION.search(description, description.rfind("\n", 0, start) + 1)
        if inline_label and inline_label.end() == start:
            start = inline_label.start()
        if len(unique) == 1 and start == unique[0][0] and not unique[0][2] and (
            _grading_reason_start(description, unique[0][1], end) is None
        ) and start not in labeled_starts and not (
            _SECTION.match(description, start) or _INLINE_LABEL.match(description, start)
        ):
            continue
        unique[0] = (start, unique[0][1], unique[0][2])
        for first, second in zip(unique, unique[1:]):
            reason = _grading_reason_start(description, first[1], second[0])
            stop = _grading_reason_end(description, reason, second[0]) if reason is not None else second[0]
            spans.append((first[0], stop))
        last = unique[-1]
        if last[2]:
            stop = _grading_reason_end(description, last[1], end)
        else:
            reason = _grading_reason_start(description, last[1], end)
            stop = _grading_reason_end(description, reason, end) if reason is not None else end
        spans.append((last[0], min(stop, end)))
    return _remove_grade_spans(description, spans), embedded_assessment


def split_assessment(text: str) -> tuple[str, dict | None]:
    discard_grade = assessment_status(text) in ("refused", "ungradable")
    text = normalize_description(text)
    boundary = _description_boundary(text)
    description = text[:_description_end(text, boundary)].rstrip() if boundary else text
    description, embedded_assessment = _remove_interleaved_grades(description)
    has_bare_rows = len([
        match for match in _BARE_SCORE_ROW.finditer(description)
        if not _inside_code_fence(description, match.start()) and not _scene_text_context(description, match.start())
    ]) >= 2
    prose_source = text[:boundary.start()] if boundary else text
    has_grading = bool(_json_grade_boundary(prose_source, 0) or any(
        not _inside_code_fence(prose_source, match.start(), descriptive=True)
        and not _scene_text_context(prose_source, match.start())
        for pattern in (_INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT, _BARE_GRADE, _BARE_SCORE_ROW,
                        _PROSE_GRADE, _GRADE_TABLE_HEADER, _GRADE_TABLE)
        for match in pattern.finditer(prose_source)
    ))
    if has_grading:
        commentaries = []
        headings = list(description_headings(description))
        for index, heading in enumerate(headings):
            end = headings[index + 1].start() if index + 1 < len(headings) else len(description)
            for match in _GRADE_COMMENTARY.finditer(description, heading.end(), end):
                if (commentaries and match.start() < commentaries[-1][1]) or _scene_text_context(
                    description, match.start(),
                ) or _inside_code_fence(description, match.start()):
                    continue
                finish = _sentence_stop(description[match.end():end])
                line_start = description.rfind("\n", 0, match.start()) + 1
                prefix = description[line_start:match.start()]
                label = next((
                    label for label in reversed(list(re.finditer(
                        r"(?<!\w)" + _GRADE_EXPLANATION.pattern.removeprefix("^"), prefix, re.IGNORECASE,
                    ))) if _sentence_stop(prefix[label.end():]) is None
                ), None)
                start = line_start + label.start() if label else match.start()
                stop = _grading_reason_end(description, match.end() + finish.end()) if finish else end
                if start == line_start and (newline := re.match(r"[ \t]*\r?\n", description[stop:])):
                    stop += newline.end()
                commentaries.append((start, min(stop, end)))
        for start, end in reversed(commentaries):
            separator = " " if start and end < len(description) and not (
                description[start - 1].isspace() or description[end].isspace()
            ) else ""
            description = description[:start] + separator + description[end:]
    lines = []
    offset = 0
    rationale_end = 0
    grade_reason_pending = False
    has_grade_table = any(
        not _inside_code_fence(description, match.start(), descriptive=True)
        and not _scene_text_context(description, match.start())
        for pattern in (_GRADE_TABLE_HEADER, _GRADE_TABLE) for match in pattern.finditer(description)
    )
    for line in description.splitlines():
        line_start = offset
        fenced = _inside_code_fence(description, offset) or re.match(r"^[ \t]*(?:`{3,}|~{3,})", line)
        scene_line = _scene_text_context(description, offset)
        offset += len(line) + 1
        if line_start < rationale_end:
            line = line[rationale_end - line_start:]
            if not line:
                continue
        if fenced or scene_line:
            lines.append(line)
            grade_reason_pending = False
            continue
        if has_grade_table and "|" in line and (
            _GRADE_TABLE.match(line) or _GRADE_TABLE_HEADER.match(description, line_start)
            or re.fullmatch(r"[ \t|:\-]+", line)
        ):
            grade_reason_pending = True
            continue
        if grade_reason_pending and _GRADE_EXPLANATION.match(line):
            end = _grading_reason_end(description, line_start)
            rationale_end = end
            line = line[end - line_start:].lstrip()
            if not line:
                continue
        if not line.strip():
            if not grade_reason_pending:
                lines.append(line)
            continue
        grade_reason_pending = False
        original = line
        normalized = line.replace("\u2019", "'").replace("\u2018", "'")
        for refusal in sorted(
            (*_INLINE_REFUSAL.finditer(normalized), *_PASSIVE_REFUSAL.finditer(normalized)),
            key=lambda match: match.start(), reverse=True,
        ):
            if _scene_text_context(line, refusal.start()):
                continue
            if grading_refusal(refusal.group()) or request_refusal(refusal.group()) or (
                refusal.re is _PASSIVE_REFUSAL and _passive_refused(refusal)
            ):
                prefix, suffix = line[:refusal.start()], line[refusal.end():]
                line = prefix + (suffix.lstrip() if not prefix or prefix.endswith((" ", "\t")) else suffix)
                if not suffix.strip() and line.rstrip().endswith(","):
                    line = line.rstrip()[:-1] + "."
        if line != original:
            line = line.rstrip()
        while score := min(
            (match for match in (
                _inline_grade_boundary(line, 0),
                *(match for pattern in (
                    _INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT, _BARE_GRADE, _PROSE_GRADE,
                    _BARE_DIMENSION_SERIES,
                    _BARE_SCORE_ROW,
                    _INLINE_BARE_SCORE_ROW,
                ) for match in pattern.finditer(line)),
            ) if match and not _scene_text_context(line, match.start()) and (
                match.re is not _BARE_SCORE_ROW or match.group("scale") or has_bare_rows
            )),
            key=lambda match: match.start(), default=None,
        ):
            grade_reason_pending = True
            stop = _sentence_stop(line[score.end():])
            end = score.end() + stop.end() if stop else len(line)
            end = _grading_reason_end(line, end)
            while _GRADE_COMMENTARY.match(line[end:].lstrip()):
                remainder = line[end:]
                commentary = remainder.lstrip()
                finish = _sentence_stop(commentary)
                end += len(remainder) - len(commentary) + (finish.end() if finish else len(commentary))
            prefix, suffix = line[:score.start()], line[end:]
            line = prefix + (suffix.lstrip() if not prefix or prefix.endswith((" ", "\t")) else suffix)
            line = line.rstrip()
        line = _PAREN_GRADE.sub(
            lambda match: match.group() if _scene_text_context(line, match.start()) or re.search(
                r"\b(?:frame|image|area|portion|covers?|fills?|occupies?)\b",
                re.split(r"[.!?]", line[:match.start()])[-1], re.IGNORECASE,
            ) else "", line,
        )
        if not line and line != original:
            continue
        lines.append(line)
    description = "\n".join(lines).strip()
    if _SECTION.fullmatch(description):
        description = ""
    if not boundary:
        return description, None if discard_grade else embedded_assessment
    payload = _assessment_payload(text, boundary)
    if payload is None or not payload.strip():
        return description, None if discard_grade else embedded_assessment
    try:
        assessment = None if discard_grade else validate(json.loads(payload), provenance=False)
    except (ValueError, TypeError, RecursionError):
        assessment = None
    return description, assessment


def _terminal_score_tail(tail: str) -> bool:
    tail = re.sub(r"\A(?:[ \t]*/[ \t]*10\b|[ \t]+out of[ \t]+(?:10|ten)\b)", "", tail, flags=re.IGNORECASE)
    tail = tail.strip(" .!?\t\r\n")
    if re.match(r"(?:[-:\u2013\u2014]|because\b|since\b|due to\b|for\b|as\b)[ \t]+", tail, re.IGNORECASE):
        tail = tail.split("\n", 1)[1] if "\n" in tail else ""
    return all(_GRADE_EXPLANATION.match(line) or _GRADE_COMMENTARY.match(line) or re.fullmatch(
        r"[*_]{0,2}" + _RUBRIC_LABEL + r"[*_]{0,2}\s*[:=]\s*\d+(?:\.\d+)?\s*/\s*\d*",
        line, re.IGNORECASE,
    ) for line in tail.splitlines() if line.strip())


def _terminal_score(text: str, start: int) -> bool:
    return any(
        not _inside_code_fence(text, match.start()) and not _scene_text_context(text, match.start())
        and (pattern is not _BARE_SCORE_ROW or match.group("scale"))
        and _terminal_score_tail(text[match.end():])
        for pattern in (_RUBRIC_SCORE, _GRADE_STATEMENT, _BARE_GRADE, _PROSE_GRADE,
                        _INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT, _BARE_SCORE_ROW, _INLINE_BARE_SCORE_ROW)
        for match in pattern.finditer(text, start)
    )


def complete_description(text: str) -> bool:
    text = normalize_description(text)
    boundary = _description_boundary(text)
    description, _ = split_assessment(text)
    if boundary and boundary.re is _SECTION and (payload := (_assessment_payload(text, boundary) or "").strip()) and not _grading_evidence(payload):
        description, _ = split_assessment(text[:boundary.start()].rstrip())
    if not valid_description(description):
        return False
    watch = re.search(r"^Watch-outs:", text, re.MULTILINE)
    if watch and not _sentence_finished(description) and (
        not boundary or boundary.re not in (_END, _DECORATED_END)
    ):
        grades = [
            match for pattern in (_INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT, _BARE_GRADE, _PROSE_GRADE,
                                  _BARE_SCORE_ROW, _GRADE_TABLE_HEADER, _GRADE_TABLE, _GRADE_FENCE, _SECTION, _INLINE_SECTION)
            for match in pattern.finditer(text, watch.end())
            if not _inside_code_fence(text, match.start(), descriptive=True)
            and not _scene_text_context(text, match.start())
            and (
                _fenced_rubric_block(text, match) if pattern is _GRADE_FENCE
                else pattern not in (_SECTION, _INLINE_SECTION) or _grading_evidence(text[match.end():].lstrip())
            )
        ]
        if match := _json_grade_boundary(text, watch.end()):
            grades.append(match)
        if grades:
            first = min(_grade_table_start(text, match.start()) if match.re in
                        (_GRADE_TABLE_HEADER, _GRADE_TABLE) else match.start() for match in grades)
            retained_watch = re.search(r"^Watch-outs:\s*(.*)", description, re.MULTILINE | re.DOTALL)
            retained = re.sub(
                r"^[ \t]*(?:[-*+][ \t]+)?[*_]{0,2}" + _RUBRIC_LABEL
                + r"[*_]{0,2}\s*[:=]\s*\d+(?:\.\d+)?\s*/\s*\d*[ \t]*\Z",
                "", retained_watch.group(1), flags=re.MULTILINE | re.IGNORECASE,
            ) if retained_watch else ""
            if retained_watch and " ".join(retained.split()) != " ".join(text[watch.end():first].split()):
                return False
    if not boundary and watch and _terminal_score(text, watch.end()):
        return True
    weak_marker = boundary and re.fullmatch(r"\s*<[A-Z_]*\s*", boundary.group(), re.IGNORECASE)
    if boundary and not weak_marker and boundary.re not in (_SECTION, _BOUNDARY, _INLINE_SECTION) and (
        boundary.re is not _JSON_START or _grading_evidence(text[boundary.start():].lstrip())
    ):
        return valid_description(description)
    if boundary:
        payload = (_assessment_payload(text, boundary) or "").lstrip(">*_#- \t\r\n")
        if _grading_evidence(payload):
            return valid_description(description)
        if boundary.re is _SECTION and (not payload or re.match(r"(?:```|\{|\[)", payload)):
            if not payload:
                prefix = text[:boundary.start()]
                earlier = _description_boundary(prefix)
                if (earlier and _grading_evidence((_assessment_payload(prefix, earlier) or "").strip())) or (
                    watch and _terminal_score(prefix, watch.end())
                ):
                    return True
            return valid_description(description) and _sentence_finished(description)
    if not boundary and (watch := re.search(r"^Watch-outs:", text, re.MULTILINE)) and any(
        _scene_text_context(text, heading.start())
        and "\n" not in text[heading.end():].strip()
        for heading in _SECTION.finditer(text, watch.end())
    ):
        return False
    # An ambiguous label alone does not prove that preceding prose finished.
    preceding = _description_sections(description)
    if preceding and all(part.strip() for part in preceding.groups()) and NO_WATCH_OUTS.fullmatch(
        " ".join(preceding.group(4).split()),
    ):
        return True
    if weak_marker:
        return valid_description(description) and _sentence_finished(description)
    completion_text = description if boundary else text
    sections = _description_sections(completion_text)
    return bool(not _inside_code_fence(completion_text, len(completion_text))
        and sections and all(part.strip() for part in sections.groups()) and (
        (_sentence_finished(completion_text)
         and (not boundary or (
             boundary.re is _SECTION and (
                 boundary.group().endswith("\n")
                 or re.match(r"(?:not\s+valid|invalid|malformed)\b", payload, re.IGNORECASE)
             )
         ) or _sentence_finished(text)))
        or NO_WATCH_OUTS.fullmatch(" ".join(sections.group(4).split()))
    ))


def _sentence_finished(text: str) -> bool:
    text = text.rstrip()
    if _quoted_scene_context(text, len(text)):
        return False
    text = text.rstrip("\"'\u201d\u2019)]*_")
    return text.endswith((".", "!", "?")) and not re.search(r"\b(?:e\.g|i\.e|vs)\.\Z", text, re.IGNORECASE)


def _description_sections(text: str):
    structural = _DESCRIPTION_HEADING.sub(
        lambda match: " " + match.group() if (
            _inside_code_fence(text, match.start()) or _quoted_scene_context(text, match.start())
            or _scene_lead_context(text, match.start(), continuations=False)
        ) else match.group(),
        text,
    )
    return _DESCRIPTION_SECTIONS.fullmatch(structural)


def description_headings(text: str):
    return (
        heading for heading in _DESCRIPTION_HEADING.finditer(text)
        if not _inside_code_fence(text, heading.start()) and not _quoted_scene_context(text, heading.start())
        and not _scene_lead_context(text, heading.start(), continuations=False)
    )


def _assessment_label_start(text: str, heading) -> int:
    line_start = text.rfind("\n", 0, heading.start()) + 1
    marker = re.search(r"(?<!\S)(?:[-*+]|\d+[.)])[ \t]+\Z", text[line_start:heading.start()])
    return line_start + marker.start() if marker else heading.start()


def _literal_label_observation(text: str, heading) -> bool:
    line_end = text.find("\n", heading.end())
    body = text[heading.end():line_end if line_end >= 0 else len(text)]
    body = re.split(r"[.!?](?:\s|\Z)", body, maxsplit=1)[0]
    return bool(not re.match(_GRADE_START, body.lstrip(), re.IGNORECASE) and re.search(
        r"\b(?:is|are|has been|have been)\s+(?:(?:partly|partially|slightly|mostly)\s+)?"
        r"(?:cut off|clipped|blurred|obscured|soft|illegible|unreadable)\b", body, re.IGNORECASE,
    ))


def _assessment_labels(text: str, start: int = 0):
    return (
        heading for pattern in (_SECTION, _INLINE_LABEL) for heading in pattern.finditer(text, start)
        if not _inside_code_fence(text, heading.start(), descriptive=True)
        and not _scene_text_context(text, heading.start())
        and not _literal_label_observation(text, heading)
    )


def valid_description(text: str) -> bool:
    if any(pattern.search(text) for pattern in (_END, _DECORATED_END, _SECTION)) and _quoted_scene_context(
        text, len(text), blockquotes=False,
    ):
        return False
    text = normalize_description(text)
    if [heading.group(1).casefold() for heading in description_headings(text)] != list(_DESCRIPTION_LABELS):
        return False
    match = _description_sections(text)
    return bool(match and all(part.strip() for part in match.groups()))


def has_description_text(text: str) -> bool:
    text = normalize_description(text, strip_preamble=False)
    headings = list(description_headings(text))
    prefix = text[:headings[0].start()].strip() if headings else text.strip()
    if headings and re.fullmatch(
        r"(?:(?:Sure|Certainly|Of course)[.!,:]?\s*)?"
        r"Here(?: is|['\u2019]s)\s+(?:(?:the|my|an?|your)\s+)?"
        r"(?:(?:requested|photo(?:graphic)?|image|visual|detailed|brief)\s+)*"
        r"(?:description|analysis)(?:\s+of\s+(?:the|this)\s+(?:image|photo))?[.!:]*",
        prefix, re.IGNORECASE,
    ):
        prefix = ""
    return bool(text.strip()) and (
        not headings or bool(prefix) or any(
            bool(content := text[
                heading.end():headings[index + 1].start() if index + 1 < len(headings) else len(text)
            ].strip()) and not (
                heading.group(1).casefold() == "watch-outs" and NO_WATCH_OUTS.fullmatch(content)
            )
            for index, heading in enumerate(headings)
        )
    )


def assessment_status(text: str) -> str:
    for start, end in reversed(_resolved_subjectivity_caveats(text)):
        text = text[:start] + " " + text[end:]
    refused = grading_refusal(text) or request_refusal(text)
    text = normalize_description(text, strip_preamble=False)
    if refused or text.startswith("(description unavailable: blocked by "):
        return "refused"
    unwrapped = text.strip("\"'\u201c\u201d\u2018\u2019")
    if text[:1] in "\"'\u201c\u2018" and not any(description_headings(text)) and (
        grading_refusal(unwrapped) or request_refusal(unwrapped)
    ):
        return "refused"
    boundary = _description_boundary(text)
    if boundary and boundary.re in (_END, _DECORATED_END):
        tail = text[boundary.end():]
        unquoted = _private_assessment_text(tail)
        if unquoted != tail:
            return assessment_status(text[:boundary.end()] + unquoted)
        json_starts, json_ends = _json_spans(unquoted)
        prose = _remove_grade_spans(unquoted, zip(json_starts, json_ends))
        if any(_payload_status(re.sub(
            r"^[ \t]*(?:[-+]|\d+[.)])[ \t]+", "", re.sub(r"[*_`~]", "", line),
        )) == "refused" for line in prose.splitlines()):
            return "refused"
        for value_start in re.finditer(r'(?m)^[ \t]*(?=[{\["])', unquoted):
            try:
                _, end = json.JSONDecoder().raw_decode(unquoted, value_start.end())
            except (ValueError, RecursionError):
                continue
            if _payload_status(unquoted[value_start.end():end]) == "refused":
                return "refused"
        prose = re.sub(r"[*_`~]", "", prose)
        prose = prose.replace("\u2018", "'").replace("\u2019", "'")
        prose = re.sub(r"""["\u201c\u201d]|(?<!\w)'|'(?!\w)""", " ", prose)
        if _grade_refusal_boundary(prose, 0):
            return "refused"
    json_starts, json_ends = _json_spans(text)
    if any(
        not _inside_code_fence(text, match.start(), descriptive=True)
        and not _scene_text_context(text, match.start())
        and not (
            (index := bisect_right(json_starts, match.start()) - 1) >= 0
            and match.start() < json_ends[index]
        )
        and _passive_refused(match)
        for match in _PASSIVE_REFUSAL.finditer(text)
    ):
        return "refused"
    watch_outs = re.search(r"^Watch-outs:", text, re.MULTILINE)
    if _grade_refusal_boundary(text, 0):
        return "refused"
    start = watch_outs.end() if watch_outs else 0
    labels = sorted(_assessment_labels(text, start), key=lambda heading: heading.start())
    for index, heading in enumerate(labels):
        end = labels[index + 1].start() if index + 1 < len(labels) else len(text)
        payload = text[heading.end():end]
        if _payload_status(payload) == "refused":
            return "refused"
    object_starts = {match.start("object") for match in _JSON_START.finditer(text)}
    label_end = watch_outs.start() if watch_outs else len(text)
    for heading in (
        heading for pattern in (_SECTION, _INLINE_LABEL)
        for heading in pattern.finditer(text, 0, label_end)
    ):
        object_start = heading.end()
        while object_start < len(text) and text[object_start].isspace():
            object_start += 1
        if (
            text[object_start:object_start + 1] in ("{", "[")
            and not _inside_code_fence(text, object_start)
            and not _scene_text_context(text, object_start)
            and not _literal_label_observation(text, heading)
        ):
            object_starts.add(object_start)
    for object_start in sorted(object_starts):
        if _inside_code_fence(text, object_start, descriptive=True) or _scene_text_context(text, object_start):
            continue
        try:
            value, _ = json.JSONDecoder().raw_decode(text, object_start)
        except (ValueError, RecursionError):
            continue
        pending = [value]
        while pending:
            item = pending.pop()
            if isinstance(item, dict):
                if _assessment_refusal_flag(item.get("refusal")):
                    return "refused"
                pending.extend(item.values())
            elif isinstance(item, list):
                pending.extend(item)
            elif isinstance(item, str) and (
                grading_refusal(item) or request_refusal(item) or any(
                    _passive_refused(match)
                    and not _inside_code_fence(item, match.start(), descriptive=True)
                    and not _scene_text_context(item, match.start())
                    for match in _PASSIVE_REFUSAL.finditer(item)
                )
            ):
                return "refused"
    payload = _assessment_payload(text, boundary) if boundary else None
    status = _payload_status(payload)
    if status != "retry":
        return status
    last = None
    end = 0
    for score in _rubric_scores(text, 0, len(text), include_fences=True):
        if score.start() < end:
            continue
        last = score
        end = _score_block_end(text, score)
    headings = sorted(
        _assessment_labels(text),
        key=lambda heading: heading.start(), reverse=True,
    )
    for heading in headings:
        if heading.start() >= end:
            return "retry"
        break
    if last:
        if last.re in (_NULL_CAPSULE, _INSUFFICIENT_GRADING):
            return "ungradable"
        if last.re is _GRADE_FENCE:
            return _payload_status(_assessment_payload(text[:end], last))
    return "retry"


def ambiguous_grading_refusal(text: str, *, retry_after_truncation: bool = False) -> bool:
    text = normalize_description(text, strip_preamble=False)
    status = assessment_status(text)
    if split_assessment(text)[1] is not None or not (
        status == "retry" or retry_after_truncation and status == "ungradable"
    ):
        return False
    boundary = _description_boundary(text)
    if boundary is None:
        return False
    tail_start = boundary.end() if boundary.re in (_END, _DECORATED_END) else boundary.start()
    tail = _private_assessment_text(text[tail_start:])
    starts, ends = _json_spans(tail)
    prose = _remove_grade_spans(tail, zip(starts, ends))
    matching = prose.replace("\u2019", "'").replace("\u2018", "'")
    candidates = [_assessment_payload(text, boundary) or ""]
    candidates.extend(
        match.group() for match in _INLINE_REFUSAL.finditer(matching)
        if not _scene_text_context(prose, match.start())
    )
    for payload in candidates:
        match = leading_refusal(payload)
        target = match.group("explanation") if match else None
        target = re.split(r"\b(?:from|using|based on|but|however)\b", target or "", maxsplit=1, flags=re.IGNORECASE)[0]
        if (
            re.match(GRADING_REFUSAL_VERB + r"\b", target, re.IGNORECASE)
            and re.search(r"\b(?:images?|photo(?:graph)?s?|pictures?)\b(?!'s\b)", target, re.IGNORECASE)
            and not limited_photo_read(payload) and not grading_qualification(payload)
        ):
            return True
    return False


def without_truncated_grades(text: str, *, grade_only: bool = False) -> str:
    status = assessment_status(text)
    text = normalize_description(text)
    watch = re.search(r"^Watch-outs:", text, re.MULTILINE)
    description, _ = split_assessment(text)
    if watch and any(
        not _scene_text_context(text, match.start())
        for pattern in (_RUBRIC_SCORE, _GRADE_STATEMENT, _BARE_GRADE, _PROSE_GRADE,
                        _INLINE_RUBRIC_SCORE, _INLINE_GRADE_STATEMENT)
        for match in pattern.finditer(text, watch.end())
    ):
        partial = re.search(
            r"^[ \t]*(?:[-*+][ \t]+)?[*_]{0,2}" + _RUBRIC_LABEL
            + r"[*_]{0,2}[ \t]*[:=][ \t]*\d+(?:\.\d+)?[ \t]*/[ \t]*\d*[ \t]*\Z",
            description, re.MULTILINE | re.IGNORECASE,
        )
        if partial and not _scene_text_context(description, partial.start()):
            description = description[:partial.start()].rstrip()
    result = description + "\n" + DESCRIPTION_END
    if status == "ungradable" and not grade_only:
        result += "\nAssessment:\nnull"
    elif status == "refused":
        result += '\nAssessment:\n{"refusal":true}'
    return result


def attempt_state(entry: object) -> dict | None:
    value = entry.get("assessment_attempt") if isinstance(entry, dict) else None
    if (
        not isinstance(value, dict) or type(value.get("rubric_version")) is not int
        or value["rubric_version"] != RUBRIC_VERSION
        or not isinstance(value.get("status"), str) or value["status"] not in {"retry", "ungradable", "refused"}
        or type(value.get("attempts")) is not int or not 1 <= value["attempts"] <= 1_000_000
        or any(type(value.get(key)) not in (int, float)
               or not math.isfinite(value[key]) or value[key] < 0 for key in ("last_at", "next_at"))
    ):
        return None
    return value


def failed_attempt(status: str, previous: dict | None = None, *, local_only: bool = False) -> dict:
    attempts = min((previous or {}).get("attempts", 0) + 1, 1_000_000)
    now = time.time()
    result = {
        "rubric_version": RUBRIC_VERSION, "status": status, "attempts": attempts,
        "last_at": now, "next_at": now + min(60 * 2 ** min(attempts - 1, 6), 3600),
    }
    if local_only:
        result["local_only"] = True
    return result


def local_only(entry: object) -> bool:
    attempt = entry.get("assessment_attempt") if isinstance(entry, dict) else None
    return isinstance(attempt, dict) and attempt.get("local_only") is True


def from_entry(entry: object) -> dict | None:
    return validate(entry.get("assessment")) if isinstance(entry, dict) else None


def with_provenance(assessment: dict, provider: str, model: str) -> dict:
    return {
        **assessment, "provider": provider, "model": model,
        "assessed_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }


def eligible_photos(threads: list[dict], *, require_complete: bool = False) -> dict[str, dict]:
    from . import threads_client, topic_graph

    photos = {}

    def walk(items):
        for item in items:
            if topic_graph._is_hidden(item):
                continue
            if require_complete and not threads_client.photo_discovery_complete(item):
                raise ValueError("Incomplete photo discovery")
            for photo in threads_client.photo_items(item):
                photos[photo["id"]] = photo
            walk(item.get("replies", []))

    for thread in threads:
        if not topic_graph._is_hidden(thread):
            walk(thread.get("replies", []))
    return photos


def load_ratings(path: Path | None = None) -> dict:
    path = path or RATINGS_PATH
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1
        or not isinstance(data.get("ratings"), dict)
        or any(not isinstance(key, str) or not key or validate(value) is None
               for key, value in data["ratings"].items())
    ):
        raise ValueError("Invalid photo rating index")
    return {key: validate(value) for key, value in data["ratings"].items()}


def write_ratings(threads: list[dict], cache: dict, previous: dict) -> bool:
    from .continuous import atomic_json

    try:
        photos = eligible_photos(threads, require_complete=True)
    except ValueError:
        print("Photo rating export deferred: incomplete photo discovery.", flush=True)
        return False
    ratings = {}
    for media_id in sorted(photos):
        candidates = [value for value in (
            from_entry(cache.get(media_id)), validate(previous.get(media_id)),
        ) if value is not None]
        rating = max(candidates, key=lambda value: (
            datetime.fromisoformat(value["assessed_at"].replace("Z", "+00:00")),
            json.dumps(value, sort_keys=True),
        )) if candidates else None
        if rating is not None:
            ratings[media_id] = rating
    atomic_json(RATINGS_PATH, {"version": 1, "ratings": ratings})
    return True


@contextmanager
def pipeline_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def backfill(threads: list[dict], cache: dict, previous: dict, state, max_photos: int, save) -> int:
    from . import vision

    attempted = 0

    def priority(item):
        media_id, _ = item
        grade = attempt_state(cache.get(media_id)) or {}
        media = state.retry.data["media"].get(media_id, {}) if state.retry is not None else {}
        return max(grade.get("attempts", 0), media.get("count", 0)), grade.get("last_at", 0)

    for media_id, photo in sorted(eligible_photos(threads, require_complete=True).items(), key=priority):
        old = cache.get(media_id)
        if from_entry(old) or validate(previous.get(media_id)):
            continue
        prior_attempt = attempt_state(old)
        if prior_attempt and (
            prior_attempt["status"] in {"refused", "ungradable"} or prior_attempt["next_at"] > time.time()
        ):
            continue
        description = old.get("description", "") if isinstance(old, dict) else old or ""
        if vision._is_stale_cached_placeholder(old):
            description = ""
        if not isinstance(description, str) or not description.strip():
            continue
        if (
            isinstance(description, str)
            and (
                (description.startswith(vision.DESCRIPTION_UNAVAILABLE_PREFIX) and "blocked by " in description)
                or vision._is_request_refusal(description) or assessment_status(description) == "refused"
            )
        ):
            continue
        if attempted >= max_photos or state.stopped():
            break
        if local_only(old) and not state.can_local():
            continue
        if not photo.get("media_url"):
            continue
        if not state.media_ready(media_id):
            continue
        attempted += 1
        state.assess = True
        before = state.gemini_requests
        before_local = state.local_requests
        _, entry = state.describe_retryable(
            media_id, photo.get("media_url"),
            **({"local_only": True} if local_only(old) else {}),
            **({"allow_grade_only": True} if description else {}),
        )
        if local_only(old) and state.memory_deferred and entry is None and (
            state.gemini_requests == before and state.local_requests == before_local
        ):
            attempted -= 1
        if time.monotonic() >= state.deadline:
            state.stop_calls = True
            if local_only(entry) and (attempt_state(entry) or {}).get("status") != "refused":
                state.last_failure = "ollama_ambiguous_refusal"
                entry = None
            if state.last_failure != "ollama_ambiguous_refusal" and (
                not entry or (attempt_state(entry) or {}).get("status") != "refused"
            ):
                break
            if entry:
                entry.pop("assessment", None)
        rating = from_entry(entry)
        actual_failure = state.last_failure is not None or (
            (state.gemini_requests > before or state.local_requests > before_local) and not state.stop_calls
        )
        if entry is not None or actual_failure:
            updated = dict(
                (entry or {}) if old is None else old if isinstance(old, dict) else {"description": old}
            )
            if not description and entry is not None:
                updated.update(entry)
            if rating is not None:
                updated["assessment"] = rating
                updated.pop("assessment_attempt", None)
            else:
                failure = attempt_state(entry) or {}
                updated["assessment_attempt"] = failed_attempt(
                    failure.get("status", "retry"), prior_attempt,
                    local_only=local_only(entry) or state.last_failure == "ollama_ambiguous_refusal" or local_only(old) and (
                        entry is None or failure.get("status") == "refused"
                        or not valid_description(entry.get("description", ""))
                    ),
                )
            cache[media_id] = updated
            save(cache)
        if state.gemini_requests > before:
            time.sleep(min(vision.MIN_SECONDS_BETWEEN_CALLS, max(0, state.deadline - time.monotonic())))
    return attempted


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys
    from . import cache as media_cache, config, threads_client, vision
    from .vision_retry import VisionRetry

    parser = argparse.ArgumentParser(description="Opt-in assessment backfill; stop publishers first. Never commits or pushes.")
    parser.add_argument("--backfill", action="store_true", required=True)
    parser.add_argument("--max-photos", type=int, default=20, help="Positive attempt cap (default: 20)")
    args = parser.parse_args(argv)
    if args.max_photos <= 0:
        parser.error("--max-photos must be positive")
    try:
        with pipeline_lock(ROOT_DIR / "cache" / "pipeline.lock"):
            config.require("THREADS_ACCESS_TOKEN", config.THREADS_ACCESS_TOKEN)
            config.validate_vision()
            previous = load_ratings()
            cache = media_cache.load_cache()
            graph = json.loads((ROOT_DIR / "docs" / "graph.json").read_text(encoding="utf-8"))
            state = vision.VisionRun(retry=VisionRetry())
            threads = [
                {"id": node["id"], "replies": threads_client.get_reply_tree(node["id"], deadline=state.deadline)}
                for node in graph["nodes"]
            ]
            attempted = backfill(threads, cache, previous, state, args.max_photos, media_cache.save_cache)
            written = write_ratings(threads, cache, previous)
            outcome = "ratings saved" if written else "rating export deferred"
            print(f"Backfill attempted {attempted} photo(s); {outcome}. Nothing committed or pushed.")
        return 0
    except Exception as exc:
        print(f"Backfill stopped: {type(exc).__name__}. Check publisher locks, configuration, and private state.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
