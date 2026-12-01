"""Curated phrase list -> keep segments (natural pauses, quiet-point edges, frame grid) -> master.wav + words.js
usage: python build_edl.py work/   (needs work/phrases.json, work/phrases_energy.npy, work/audio48.wav)"""
import sys, os, re, json
import numpy as np
from scipy.io import wavfile

work = sys.argv[1]
FPS = 30

# usage: python build_edl.py work/ phrases.json keep.json outprefix
#   keep.json: [[phrase index, corrected Kanglish text, pause kind s|c|m|q|e, (optional start, end override)], ...]
PH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(work, "phrases.json")
P = json.load(open(PH, encoding="utf-8"))
db = np.load(os.path.splitext(PH)[0] + "_energy.npy")
KEEP = json.load(open(sys.argv[3], encoding="utf-8"))
OUT = sys.argv[4] if len(sys.argv) > 4 else ""
for k in KEEP:
    if len(k) > 3:
        P[k[0]] = dict(P[k[0]], s=k[3] if k[3] is not None else P[k[0]]["s"], e=k[4] if len(k) > 4 and k[4] is not None else P[k[0]]["e"])
KEEP = [tuple(k[:3]) for k in KEEP]
GAP = {"s": 0.40, "c": 0.28, "m": 0.16, "q": 0.62, "e": 0.0}


def quiet(t, win=0.04):
    a, b = int((t - win) * 100), int((t + win) * 100) + 1
    a, b = max(a, 0), min(b, len(db))
    return (a + int(np.argmin(db[a:b]))) / 100


def q(t):
    return round(t * FPS) / FPS


segs = []   # [src_a, src_b, [phrase indices]]
for k, (pi, txt, kind) in enumerate(KEEP):
    p = P[pi]
    nxt = KEEP[k + 1][0] if k + 1 < len(KEEP) else None
    prev = KEEP[k - 1][0] if k else None
    g = GAP[kind]
    # lead-in: at most 0.12 s, never into the previous source phrase
    lead_room = p["s"] - (P[pi - 1]["e"] + 0.04 if pi > 0 else 0)
    if lead_room < 0:   # neighbour index is not the neighbour in time (appended phrase)
        lead_room = 0.3
    if prev == pi - 1 and segs and p["s"] - P[prev]["e"] <= GAP[KEEP[k - 1][2]] + 0.02:
        segs[-1][1] = None   # continue the running segment
        segs[-1][2].append(k)
    else:
        pre = min(0.12 if k else 0.20, lead_room)
        segs.append([p["s"] - pre, None, [k]])
    # tail: share of the pause after this phrase, never into the next source phrase
    tail_room = (P[pi + 1]["s"] - 0.04 if pi + 1 < len(P) else p["e"] + 1) - p["e"]
    if tail_room < 0:
        tail_room = 0.5
    if kind == "e":
        post = min(0.9, tail_room)
    elif nxt == pi + 1 and P[nxt]["s"] - p["e"] <= g + 0.02:
        post = None      # natural gap kept inside the running segment
    else:
        post = min(max(g - 0.12, 0.06), tail_room)
    if post is not None:
        segs[-1][1] = p["e"] + post

keeps = []
for a, b, ks in segs:
    a, b = quiet(a), quiet(b)
    keeps.append([q(a), q(b), ks])

# render master audio from the 48 kHz source with 12 ms fades at every join
sr, x = wavfile.read(os.path.join(work, "audio48.wav"))
x = x.astype(np.float32) / 32768.0
out, offs, acc = [], [], 0.0
fade = int(0.012 * sr)
for a, b, ks in keeps:
    seg = x[int(round(a * sr)): int(round(b * sr))].copy()
    ramp = np.linspace(0, 1, fade)[:, None] if seg.ndim == 2 else np.linspace(0, 1, fade)
    seg[:fade] *= ramp
    seg[-fade:] *= ramp[::-1]
    out.append(seg)
    offs.append([a, b, round(acc, 4)])
    acc += b - a
master = np.concatenate(out)
wavfile.write(os.path.join(work, OUT + "master.wav"), sr, (np.clip(master, -1, 1) * 32767).astype(np.int16))


def to_master(t):
    for a, b, o in offs:
        if a - 1e-3 <= t <= b + 1e-3:
            return round(o + min(max(t, a), b) - a, 3)
    return None


# words: spread over the voiced frames of each phrase, weighted by vowel groups
thr = max(np.percentile(db, 30) + 6, np.percentile(db, 90) - 26)
words, phrases = [], []
for k, (pi, txt, kind) in enumerate(KEEP):
    p = P[pi]
    fa, fb = int(p["s"] * 100), int(p["e"] * 100)
    v = np.convolve((db[fa:fb] > thr).astype(float), np.ones(3) / 3, mode="same") > 0.34
    vt = np.nonzero(v)[0]
    if len(vt) == 0:
        vt = np.arange(fb - fa)
    toks = txt.split()
    wts = [max(1, len(re.findall(r"[aeiouy]+", t.lower()))) + (0.6 if re.search(r"[.,?]$", t) else 0) for t in toks]
    cum = np.concatenate([[0], np.cumsum(wts)]) / sum(wts)
    for j, tok in enumerate(toks):
        i0 = vt[min(int(cum[j] * len(vt)), len(vt) - 1)]
        i1 = vt[min(max(int(cum[j + 1] * len(vt)) - 1, 0), len(vt) - 1)]
        s, e = to_master((fa + i0) / 100), to_master((fa + i1 + 1) / 100)
        words.append({"w": tok, "s": s, "e": max(e, s + 0.08), "k": k})
    phrases.append({"k": k, "text": txt, "s": to_master(p["s"]), "e": to_master(p["e"]), "src": [p["s"], p["e"]]})

W = {"duration": round(acc, 3), "fps": FPS, "words": words, "phrases": phrases,
     "keeps": [[a, b, o] for a, b, o in offs]}
json.dump(W, open(os.path.join(work, OUT + "master_words.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(work, OUT + "words.js"), "w", encoding="utf-8") as f:
    f.write("window.WORDS = " + json.dumps(W, ensure_ascii=False) + ";\n")
print(f"master {acc:.2f}s from {len(keeps)} segments")
for ph in phrases:
    print(f"  {ph['s']:6.2f}-{ph['e']:6.2f}  {ph['text']}")
