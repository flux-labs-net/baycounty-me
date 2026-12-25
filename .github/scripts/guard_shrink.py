"""Keep the last good copy of a fetched file when a refresh comes back empty or much smaller.

Runs in the scheduled refresh workflows after the fetch steps and before the rebuild:

    python3 .github/scripts/guard_shrink.py data/schools/bay/zones.json data/schools/bay/schools.json ...

For each file it counts the records (a top-level list, or the longest list inside a top-level object, such as
"zones" or "schools") in the fetched copy and in the committed copy (git HEAD). When the committed copy had records
and the new one has none, or fewer than MIN_RATIO of them, the committed copy is put back and the problem is written
to $GITHUB_OUTPUT as `alert`, so notify_admins.py emails the admins. Exits 0 either way, so the rest of the refresh
still runs on the good data.

Why: on 2026-12-08 the county GIS server answered the school attendance zone query with zero zones, the weekly
refresh saved that, and the /schools zone finder, the school-zones download and the app data went empty.
"""
import json
import os
import subprocess
import sys

MIN_RATIO = 0.5  # a fetch that loses more than half its records is held back for a look
MIN_OLD = 4      # files with only a few records can swing a lot; only an empty result counts for those


def count(obj):
    """Number of records in a fetched file: a list's length, or the longest list in an object (one level down)."""
    if isinstance(obj, list):
        return len(obj)
    if isinstance(obj, dict):
        lists = [len(v) for v in obj.values() if isinstance(v, list)]
        if lists:
            return max(lists)
        subs = [count(v) for v in obj.values() if isinstance(v, dict)]
        subs = [n for n in subs if n is not None]
        return sum(subs) if subs else None
    return None


def verdict(old_n, new_n, min_ratio=MIN_RATIO):
    """None when the new copy is fine, else a short reason. Pure, so it can be tested."""
    if old_n is None or new_n is None or old_n == 0:
        return None
    if new_n == 0:
        return f'came back empty (had {old_n:,})'
    if old_n >= MIN_OLD and new_n < old_n * min_ratio:
        return f'shrank from {old_n:,} to {new_n:,} records'
    return None


def committed(path):
    try:
        raw = subprocess.run(['git', 'show', f'HEAD:{path}'], capture_output=True, check=True).stdout
        return json.loads(raw)
    except (subprocess.CalledProcessError, ValueError):
        return None


def main(paths):
    alerts = []
    for path in paths:
        try:
            new = json.load(open(path))
        except (FileNotFoundError, ValueError) as e:
            new = None
            print(f'{path}: unreadable ({e})', file=sys.stderr)
        old = committed(path)
        if old is None:
            continue
        why = verdict(count(old), count(new) if new is not None else 0)
        if why:
            subprocess.run(['git', 'checkout', 'HEAD', '--', path], check=True)
            msg = f'{path} {why}; kept the last good copy'
            print(f'::warning title=Refresh held back::{msg}')
            alerts.append(msg)
        else:
            print(f'{path}: ok ({count(old)} -> {count(new)})')
    out = os.environ.get('GITHUB_OUTPUT')
    if alerts and out:
        with open(out, 'a') as f:
            f.write('alert=' + ' | '.join(alerts) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
