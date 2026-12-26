# shellcheck shell=bash
# Simulator helpers for the Mac CI jobs. Source it: `. scripts/ci_sim.sh` (from ios/).
#
# ci_device [pattern]  prints this job's booted simulator ("CI <runner name>").
#                      pattern picks the iPhone model (default: the newest "iPhone NN Pro").
# ci_shot <dev> <png> [text] [away-from-home]  saves a screenshot once the screen stops changing:
#                      at least CI_SHOT_MIN seconds (default 3), then as soon as the screen has looked the same
#                      for 2 seconds (three matching pictures 1 second apart), at most CI_SHOT_MAX seconds
#                      (default 16). Retry a blank capture once. If text is given,
#                      wait for it to appear on the requested screen.

ci_check_xcode() {
  if [ -z "${DEVELOPER_DIR:-}" ] || [ ! -x "$DEVELOPER_DIR/usr/bin/xcodebuild" ]; then
    printf '::error::Pinned Xcode is missing at %s. Update DEVELOPER_DIR in this workflow to an installed Xcode with iOS and watchOS simulators.\n' "${DEVELOPER_DIR:-<unset>}"
    return 1
  fi
  xcodebuild -version
}

ci_phone_screen_text() {
  case "$1" in
    home|home:*) echo "Civic Ledger" ;;
    setup) echo "Where do you live" ;;
    myhome) echo "Alerts for your home" ;;
    tab:living) echo "Explore Bay County" ;;
    tab:governments) echo "Officials, leaders and candidates" ;;
    tab:money) echo "Your money" ;;
    gov:county) echo "Bay County, FL" ;;
    person) echo "Clair Pease" ;;
    record:contract) echo "Contract" ;;
    restaurants|restaurants:*) echo "Restaurant, owner or street" ;;
    beaches) echo "Today at the beach" ;;
    events) echo "Events in Bay County" ;;
    tax) echo "Tax Dollars" ;;
    tab:meetings) echo "Meetings All" ;;
    tab:search) echo "Plain answers" ;;
    taxbill) echo "Your tax bill" ;;
    gov:lh) echo "Lynn Haven" ;;
    recordslibrary) echo "Every dataset" ;;
  esac
}

ci_device() {
  local pattern=${1:-"iPhone [0-9]+ Pro"}
  local name="CI ${RUNNER_NAME:-local}${1:+ $1}"
  local dev
  dev=$(xcrun simctl list devices available -j | python3 -c '
import json, sys
name = sys.argv[1]
for devs in json.load(sys.stdin)["devices"].values():
    for d in devs:
        if d["name"] == name and d.get("isAvailable", True):
            print(d["udid"]); raise SystemExit' "$name")
  if [ -z "$dev" ]; then
    local runtime type
    runtime=$(xcrun simctl list runtimes -j | python3 -c '
import json, sys
r = [x for x in json.load(sys.stdin)["runtimes"] if x["isAvailable"] and x["platform"] == "iOS"]
print(r[-1]["identifier"])')
    type=$(xcrun simctl list devicetypes -j | python3 -c '
import json, re, sys
pat = re.compile("^" + sys.argv[1] + "$")
t = [x for x in json.load(sys.stdin)["devicetypes"] if pat.match(x["name"])]
t.sort(key=lambda x: int(re.search(r"\d+", x["name"]).group()))
print(t[-1]["identifier"])' "$pattern")
    dev=$(xcrun simctl create "$name" "$type" "$runtime")
  fi
  xcrun simctl boot "$dev" >/dev/null 2>&1 || true
  xcrun simctl bootstatus "$dev" -b >/dev/null
  echo "$dev"
}

ci_shot() {
  local dev=$1 out=$2 expected=${3:-} mode=${4:-} min=${CI_SHOT_MIN:-3} max=${CI_SHOT_MAX:-16}
  local work status=0
  if [ -z "${CI_SCREENSHOT_CHECK:-}" ]; then
    local checker_dir
    checker_dir=$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/ci-screenshot-check.XXXXXX") || return 1
    swiftc -O "$(dirname "${BASH_SOURCE[0]}")/check_screenshot.swift" -o "$checker_dir/check" || return 1
    CI_SCREENSHOT_CHECK="$checker_dir/check"
  fi
  work=$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/ci-shot.XXXXXX") || return 1
  ci_capture "$dev" "$work" "$min" "$max" "$expected" "$mode" || status=$?
  if [ "$status" -eq 10 ]; then
    printf 'Blank screenshot, retrying %s\n' "$out" >&2
    status=0
    ci_capture "$dev" "$work" 10 "$max" "$expected" "$mode" || status=$?
  fi
  case "$status" in
    0) mv -f "$work/current.png" "$out" || status=$? ;;
    10) printf '::error::Blank screenshot after retry: %s\n' "$out" >&2 ;;
    11) printf '::error::Screenshot %s did not show "%s"\n' "$out" "${expected:-the requested screen}" >&2
        cp -f "$work/current.png" "${out%.png}.failed.png" 2>/dev/null || true ;;
    *) printf '::error::Could not capture or check screenshot: %s\n' "$out" >&2 ;;
  esac
  rm -rf "$work"
  return "$status"
}

ci_capture() {
  local dev=$1 work=$2 min=$3 max=$4 expected=$5 mode=$6
  local current="$work/current.png" prev="$work/previous.png" waited=$min same=0
  local status
  rm -f "$current" "$prev"
  sleep "$min"
  while :; do
    xcrun simctl io "$dev" screenshot "$current" >/dev/null || return 2
    if cmp -s "$current" "$prev"; then same=$((same + 1)); else same=0; fi
    if [ "$same" -ge 2 ] || [ "$waited" -ge "$max" ]; then
      status=0
      "$CI_SCREENSHOT_CHECK" "$current" "$expected" "$mode" || status=$?
      # Without a destination label, a changing screen at the deadline
      # may still be showing a loading spinner.
      if [ "$status" -eq 0 ] && [ "$mode" = away-from-home ] && [ "$same" -lt 2 ]; then
        status=11
      fi
      # An old screen can hold still while its destination is loading.
      if [ "$status" -ne 11 ] || [ "$waited" -ge "$max" ]; then return "$status"; fi
      same=0
    fi
    mv -f "$current" "$prev" || return 2
    sleep 1; waited=$((waited + 1))
  done
}
