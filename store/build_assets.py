#!/usr/bin/env python3
"""Builds every store and launch image from the raw screenshots of .github/workflows/store-screenshots.yml.

Usage (repo root): python3 store/build_assets.py <store-ios dir> <store-android dir> [<wear-screens dir>]
  store-ios      the workflow's iPhone artifact (home.png, tab_search.png, ... and watch/watch_*.png), or - if
                 there is none yet (then the art is drawn around the Android shots)
  store-android  the workflow's Android artifact (same names, from the Pixel emulator)
  wear-screens   optional: android.yml's wear-screens artifact, or ./gradlew :wear:testDebugUnitTest -Dfullres=<dir>

Writes ios/store/{screenshots,watch,creative}, android/store/{screenshots,wear,icon-512.png,feature-graphic.png} and
store/launch/ (share images for the launch posts). Captions and order: ios/store/captions.json.
Needs node with playwright (the framing scripts) and Pillow.
"""
import json, os, shutil, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ios_raw, and_raw = sys.argv[1], sys.argv[2]
wear_raw = sys.argv[3] if len(sys.argv) > 3 else None
caps = json.load(open(os.path.join(ROOT, 'ios/store/captions.json')))
tmp = tempfile.mkdtemp()


def frame(out, w, h, raw, shots):
    spec = {'out': out, 'w': w, 'h': h,
            'shots': [dict(c, img=os.path.join(raw, c['screen'] + '.png')) for c in shots]}
    missing = [s['img'] for s in spec['shots'] if not os.path.exists(s['img'])]
    if missing:
        sys.exit('missing raw shots: ' + ', '.join(missing))
    path = os.path.join(tmp, os.path.basename(out) + '.json')
    json.dump(spec, open(path, 'w'))
    if os.path.isdir(out):
        shutil.rmtree(out)
    subprocess.run(['node', os.path.join(ROOT, 'ios/scripts/store_screenshots.js'), path], check=True)
    for f in os.listdir(out):  # the stores refuse an alpha channel
        Image.open(os.path.join(out, f)).convert('RGB').save(os.path.join(out, f))


if ios_raw != '-':  # '-' = no iPhone shots yet: build the Play set, and draw the art around the Android shots
    frame(os.path.join(ROOT, 'ios/store/screenshots'), 1320, 2868, ios_raw, caps)
frame(os.path.join(ROOT, 'android/store/screenshots'), 1080, 1920, and_raw, [c for c in caps if not c.get('ios_only')])

# Apple Watch: the simulator's own size (416 x 496 on a 46 mm Series watch), flattened.
watch = os.path.join(ROOT, 'ios/store/watch')
if ios_raw != '-' and os.path.isdir(os.path.join(ios_raw, 'watch')):
    shutil.rmtree(watch, ignore_errors=True); os.makedirs(watch)
    for i, n in enumerate(['brief', 'clear', 'alerts', 'faces'], 1):
        src = os.path.join(ios_raw, 'watch', f'watch_{n}.png')
        if os.path.exists(src):
            Image.open(src).convert('RGB').save(os.path.join(watch, f'{i:02d}-{n}.png'))

# Wear OS: square, unframed, at least 384 x 384 (Play's rule).
if wear_raw:
    wear = os.path.join(ROOT, 'android/store/wear')
    shutil.rmtree(wear, ignore_errors=True); os.makedirs(wear)
    for i, n in enumerate(['brief', 'brief-clear', 'alerts', 'alert'], 1):
        Image.open(os.path.join(wear_raw, f'{n}_round.png')).convert('RGB').save(os.path.join(wear, f'{i:02d}-{n}.png'))

# Icons, feature graphic and launch posts, drawn around the iPhone shots.
art = os.path.join(tmp, 'art')
subprocess.run(['node', os.path.join(ROOT, 'store/creative.js'), art, and_raw if ios_raw == '-' else ios_raw], check=True)
creative = os.path.join(ROOT, 'ios/store/creative')
shutil.rmtree(creative, ignore_errors=True); os.makedirs(creative)
shutil.copy(os.path.join(art, 'app-icon-1024.png'), creative)
shutil.copy(os.path.join(art, 'play-icon-512.png'), os.path.join(ROOT, 'android/store/icon-512.png'))
shutil.copy(os.path.join(art, 'feature-graphic.png'), os.path.join(ROOT, 'android/store/feature-graphic.png'))
launch = os.path.join(ROOT, 'store/launch')
shutil.rmtree(launch, ignore_errors=True); os.makedirs(launch)
for f in os.listdir(art):
    if f.startswith('share-'):
        shutil.copy(os.path.join(art, f), launch)
print('done:', ', '.join(sorted(os.listdir(launch))))
