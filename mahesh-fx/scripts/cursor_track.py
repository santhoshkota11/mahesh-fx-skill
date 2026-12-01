"""Track the TradingView crosshair (1-px dashed grey lines, ~157 grey) in a screen recording.
usage: python cursor_track.py video.mp4 out.json t0-t1 [t0-t1 ...]   (samples at 15 fps)"""
import sys, json
import numpy as np, cv2

src, out = sys.argv[1], sys.argv[2]
ranges = [tuple(map(float, r.split("-"))) for r in sys.argv[3:]]
cap = cv2.VideoCapture(src)
X0, X1, Y0, Y1 = 40, 1830, 90, 1010     # chart area (excludes toolbars + price axis)


def find(frame):
    a = frame[Y0:Y1, X0:X1].astype(np.int16)
    b, g, r = a[..., 0], a[..., 1], a[..., 2]
    grey = (np.abs(r - g) <= 4) & (np.abs(g - b) <= 4) & (r >= 135) & (r <= 180)
    cols = grey.sum(axis=0)
    rows = grey.sum(axis=1)
    cx, cy = int(np.argmax(cols)), int(np.argmax(rows))
    okx = cols[cx] > (Y1 - Y0) * 0.16
    oky = rows[cy] > (X1 - X0) * 0.11
    return (cx + X0 if okx else None, cy + Y0 if oky else None)


res = {}
for t0, t1 in ranges:
    pts = []
    t = t0
    while t <= t1 + 1e-6:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if ok:
            x, y = find(fr)
            pts.append([round(t, 3), x, y])
        t += 1 / 15
    res[f"{t0}-{t1}"] = pts
    got = sum(1 for p in pts if p[1] is not None and p[2] is not None)
    print(f"{t0}-{t1}: {got}/{len(pts)} frames with crosshair")
json.dump(res, open(out, "w"), indent=0)
