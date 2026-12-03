#!/usr/bin/env bash
set -euo pipefail
set +x

if (( $# != 0 )); then
  echo "Usage: bash unlock_keyring_and_push.sh" >&2
  exit 2
fi

export DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus"

echo "Replacing the keyring daemon may affect desktop applications using it."
IFS= read -r -s -p "Keyring password: " password </dev/tty
printf '\n' >/dev/tty
[[ -n "$password" ]] || exit 1
trap 'unset password' EXIT

printf '%s' "$password" |
  gnome-keyring-daemon --daemonize --replace --unlock --components=secrets
unset password

locked=$(busctl --user get-property org.freedesktop.secrets \
  /org/freedesktop/secrets/collection/login \
  org.freedesktop.Secret.Collection Locked)

printf 'Login keyring locked: %s\n' "$locked"
if [[ "$locked" != "b false" ]]; then
  echo "Keyring is still locked; not attempting git push." >&2
  exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
GIT_TERMINAL_PROMPT=0 git push
