#!/bin/sh
# Bitwarden Patched browser extension installer for Linux. It writes a browser policy, so the browser
# itself downloads the extension and keeps it updated.
#   sh install.sh chrome|chromium|brave|edge|firefox     install
#   sh install.sh remove <browser>                       uninstall
#   sh install.sh status                                 published version and what is set up here
set -eu

SITE=${BWP_SITE:-https://mkalmousli.github.io/BitwardenPatched}
ROOT=${BWP_ROOT:-}   # prefix for the policy folders, used by the tests
FF_ID=nanowarden@mkalmousli.github.io
FF_FILE=$ROOT/etc/firefox/policies/policies.json
CHROMIUMS="chrome chromium brave edge"

die() { echo "error: $*" >&2; exit 1; }
fetch() { curl -fsSL "$SITE/$1"; }
as_root() { if [ -n "$ROOT" ] || [ "$(id -u)" = 0 ]; then "$@"; else sudo "$@"; fi; }

policy_dirs() {
  case $1 in
    chrome) echo "$ROOT/etc/opt/chrome/policies/managed" ;;
    chromium) echo "$ROOT/etc/chromium/policies/managed $ROOT/etc/chromium-browser/policies/managed" ;;
    brave) echo "$ROOT/etc/brave/policies/managed" ;;
    edge) echo "$ROOT/etc/opt/edge/policies/managed" ;;
    *) die "unknown browser '$1' (use: $CHROMIUMS firefox)" ;;
  esac
}

# Adds or removes only our entry in Firefox's single policies.json, keeping everything else.
firefox_policy() {
  command -v python3 >/dev/null || die "python3 is needed to edit $FF_FILE"
  as_root python3 -I - "$FF_FILE" "$FF_ID" "$1" <<'PY'
import json, os, sys
path, addon, url = sys.argv[1:]
data = json.load(open(path)) if os.path.exists(path) else {}
settings = data.setdefault("policies", {}).setdefault("ExtensionSettings", {})
if url:
    settings[addon] = {"installation_mode": "normal_installed", "install_url": url}
else:
    settings.pop(addon, None)
os.makedirs(os.path.dirname(path), exist_ok=True)
json.dump(data, open(path, "w"), indent=2)
PY
}

install_firefox() {
  url=$(fetch firefox/updates.json 2>/dev/null | sed -n 's/.*"update_link": *"\([^"]*\)".*/\1/p') || url=
  [ -n "$url" ] || die "no signed Firefox add-on is published yet, so Firefox cannot install it. Nothing was changed."
  firefox_policy "$url"
}

install_chromium() {
  dirs=$(policy_dirs "$1")
  id=$(fetch chrome/updates.xml | sed -n "s/.*appid=[\"']\([a-p]*\)[\"'].*/\1/p")
  [ -n "$id" ] || die "could not read the extension id from $SITE/chrome/updates.xml"
  for d in $dirs; do
    other=$(grep -ls '"ExtensionSettings"' "$d"/*.json | grep -v '/bitwarden-patched.json$' || true)
    [ -z "$other" ] || die "$other already sets ExtensionSettings; add $id there instead. Nothing was changed."
  done
  for d in $dirs; do
    as_root mkdir -p "$d"
    printf '{"ExtensionSettings": {"%s": {"installation_mode": "normal_installed", "update_url": "%s"}}}\n' \
      "$id" "$SITE/chrome/updates.xml" | as_root tee "$d/bitwarden-patched.json" >/dev/null
    as_root chmod 644 "$d/bitwarden-patched.json"
  done
}

remove() {
  if [ "$1" = firefox ]; then
    [ ! -f "$FF_FILE" ] || firefox_policy ""
  else
    dirs=$(policy_dirs "$1")
    for d in $dirs; do as_root rm -f "$d/bitwarden-patched.json"; done
  fi
  echo "Removed for $1. Restart the browser."
}

status() {
  v=$(fetch chrome/updates.xml 2>/dev/null | sed -n 's/.*<updatecheck[^>]* version="\([^"]*\)".*/\1/p') || v=
  echo "Published for Chromium browsers: ${v:-unavailable}"
  if fetch firefox/updates.json >/dev/null 2>&1; then echo "Published for Firefox: yes"
  else echo "Published for Firefox: no signed add-on yet"; fi
  for b in $CHROMIUMS; do
    state="not set up"
    for d in $(policy_dirs "$b"); do [ ! -f "$d/bitwarden-patched.json" ] || state="set up, updates itself"; done
    echo "  $b: $state"
  done
  if grep -qs "$FF_ID" "$FF_FILE"; then echo "  firefox: set up, updates itself"; else echo "  firefox: not set up"; fi
}

[ "$(uname -s)" = Linux ] || die "this installer is Linux only; see $SITE/#browser"
case ${1:-} in
  status) status; exit ;;
  remove) remove "${2:?which browser?}"; exit ;;
  firefox) install_firefox ;;
  chrome|chromium|brave|edge) install_chromium "$1" ;;
  *) die "usage: install.sh chrome|chromium|brave|edge|firefox | remove <browser> | status" ;;
esac
echo "Set up for $1. Restart the browser; it installs the extension and keeps it updated."
