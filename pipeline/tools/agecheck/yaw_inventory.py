# Head yaw (insightface pose[1]) and face-model age on each character's hero,
# face-front, face-34 and body-34 anchors. Measurement only; renders nothing.
# Run from pipeline/ on the pod: python tools/agecheck/yaw_inventory.py
import sys, glob, json
sys.path.insert(0, '.')
from common import *
face = Face()
rows = []
for d in sorted(glob.glob('/workspace/rotn/hub/characters/*')):
    r = {'ch': 'CH' + d.split('/')[-1][:2]}
    for n in ('hero', 'face-front', 'face-34', 'body-34'):
        fs = face.all(Image.open(f'{d}/anchors/{n}.png').convert('RGB'))
        f = fs[0] if len(fs) == 1 else None
        r[n] = None if f is None else [round(float(f.pose[1]), 1), int(f.age)]
    rows.append(r); print(json.dumps(r), flush=True)
json.dump(rows, open('/workspace/rotn/logs/agecheck2/yaw_inventory.json', 'w'), indent=1)
