import json, subprocess, os, sys
def _ff():
    import os, shutil
    if os.environ.get("FFMPEG") and os.path.isfile(os.environ["FFMPEG"]): return os.environ["FFMPEG"]
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return shutil.which("ffmpeg") or "ffmpeg"
FF = _ff()
SRC = os.environ["SRC"]   # the raw lecture video (set SRC=... before running)
# usage: python screen_seq.py master_words.json film_dir cursor.json A:t0-t1 [B:t0-t1 ...]
W = json.load(open(sys.argv[1], encoding="utf-8"))
FILM = sys.argv[2]
keeps = W["keeps"]
cur = json.load(open(sys.argv[3]))
pts = [p for v in cur.values() for p in v if p[1] is not None and p[2] is not None]
# drop single-sample outliers (> 450 px from both neighbours)
pts = [p for i, p in enumerate(pts) if not (0 < i < len(pts) - 1 and
       min(abs(p[1] - pts[i - 1][1]) + abs(p[2] - pts[i - 1][2]), abs(p[1] - pts[i + 1][1]) + abs(p[2] - pts[i + 1][2])) > 450)]
def m2s(t):
    for a, b, o in keeps:
        if o - 1e-6 <= t <= o + (b - a) + 1e-6: return a + (t - o)
    # inside a gap: nearest edge
    best = min(keeps, key=lambda k: min(abs(t - k[2]), abs(t - k[2] - (k[1] - k[0]))))
    a, b, o = best
    return a if t < o else b
WIN = {a.split(":")[0]: tuple(map(float, a.split(":")[1].split("-"))) for a in sys.argv[4:]}
out = {}
for name, (t0, t1) in WIN.items():
    d = f"{FILM}/assets/scr{name}"; os.makedirs(d, exist_ok=True)
    n = int(round((t1 - t0) * 30))
    times = [t0 + i / 30 for i in range(n)]
    # extract each needed source frame: group into runs of consecutive source frames
    runs, cur_run = [], None
    for i, t in enumerate(times):
        s = m2s(t)
        if cur_run and abs(s - (cur_run[1] + 1/30)) < 0.02:
            cur_run[1] = s; cur_run[2] += 1
        else:
            if cur_run: runs.append(cur_run)
            cur_run = [s, s, 1, i]
    runs.append(cur_run)
    for s0, s1, cnt, i0 in runs:
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{s0:.4f}", "-i", SRC, "-frames:v", str(cnt), "-r", "30",
                        "-vf", "scale=1920:1080", "-q:v", "3", "-start_number", str(i0), f"{d}/%05d.jpg"], check=True)
    # cursor path in film time (only frames where the crosshair was found)
    path = []
    for t in times[::2]:
        s = m2s(t)
        if not pts: continue
        near = min(pts, key=lambda p: abs(p[0] - s))
        if abs(near[0] - s) < 0.1 and near[1] is not None and near[2] is not None:
            path.append([round(t, 3), near[1], near[2]])
    out[name] = {"t0": t0, "t1": t1, "count": n, "path": path}
    print(name, n, "frames,", len(runs), "runs,", len(path), "cursor pts")
open(f"{FILM}/assets/screens.js", "w").write("window.SCREENS = " + json.dumps(out) + ";\n")
