"""Loop the 30 s track on a downbeat to the film length; write bed.wav + film-time beat grid (beats.js).
usage: python music_bed.py track.music.json track.wav out_dir duration"""
import sys, json
import numpy as np
from scipy.io import wavfile

meta = json.load(open(sys.argv[1]))
sr, x = wavfile.read(sys.argv[2])
x = x.astype(np.float32) / 32768.0
out_dir, D = sys.argv[3], float(sys.argv[4])
downs = meta["downbeats"]
beat = 60 / meta["bpm"]
loop_a, loop_b = downs[0], downs[-1]          # bar 0 (2.016) ... last downbeat (29.72)
xf = int(0.06 * sr)

pieces, film_downs, t_film = [], [], 0.0
src_a = 0.0
while t_film < D + 1:
    seg = x[int(src_a * sr): int(loop_b * sr) + xf]
    # downbeats of this pass in film time
    film_downs += [round(t_film + d - src_a, 3) for d in downs if src_a <= d < loop_b]
    pieces.append(seg)
    t_film += loop_b - src_a
    src_a = loop_a
# equal-power crossfade at every loop joint (the loop starts exactly on a downbeat)
bed = pieces[0]
for p in pieces[1:]:
    fo = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
    fi = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    head = bed[:-xf]
    joint = bed[-xf:] * fo + p[:xf] * fi
    bed = np.concatenate([head, joint, p[xf:]])
n = int(D * sr)
bed = bed[:n]
# fade out over the last 2.6 s
fl = int(2.6 * sr)
bed[-fl:] *= np.linspace(1, 0, fl)[:, None] ** 1.6
wavfile.write(f"{out_dir}/bed.wav", sr, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
film_downs = [d for d in film_downs if d < D]
beats = sorted({round(d + k * beat, 3) for d in film_downs for k in range(4) if d + k * beat < D})
grid = {"bpm": meta["bpm"], "beats": beats, "downbeats": film_downs,
        "phrases": film_downs[::2], "accents": [], "drop": None, "sections": []}
open(f"{out_dir}/beats.js", "w").write("window.MUSIC = " + json.dumps(grid) + ";\n")
print("downbeats", film_downs)
