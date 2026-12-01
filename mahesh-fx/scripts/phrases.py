"""Split source regions into pause-bounded phrases (10 ms energy) and transcribe each with Sarvam.
usage: python phrases.py audio16k.wav out.json 0-100 190-236 ...
key from env SARVAM_API_KEY."""
import sys, os, json, io
import numpy as np, requests
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor

wav, out = sys.argv[1], sys.argv[2]
regions = [tuple(map(float, r.split("-"))) for r in sys.argv[3:]]
key = os.environ["SARVAM_API_KEY"]
sr, x = wavfile.read(wav)
x = x.astype(np.float32) / 32768.0
hop = int(sr * 0.01)
n = len(x) // hop
db = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12))
np.save(os.path.splitext(out)[0] + "_energy.npy", db)
thr = max(np.percentile(db, 30) + 6, np.percentile(db, 90) - 26)
voiced = np.convolve((db > thr).astype(float), np.ones(5) / 5, mode="same") > 0.5

phr = []
for a, b in regions:
    fa, fb = int(a * 100), min(int(b * 100), n)
    v = voiced[fa:fb]
    segs, i = [], 0
    while i < len(v):
        if v[i]:
            j = i
            while j < len(v) and v[j]:
                j += 1
            segs.append([fa + i, fa + j])
            i = j
        else:
            i += 1
    # merge gaps < 0.22 s, drop blips < 0.08 s
    m = []
    for s in segs:
        if m and s[0] - m[-1][1] < 22:
            m[-1][1] = s[1]
        else:
            m.append(s)
    m = [s for s in m if s[1] - s[0] >= 8]
    # merge phrases shorter than 0.7 s into the nearer neighbour when the gap < 0.45 s
    k = 0
    while k < len(m):
        if m[k][1] - m[k][0] < 70 and len(m) > 1:
            gl = m[k][0] - m[k - 1][1] if k > 0 else 1e9
            gr = m[k + 1][0] - m[k][1] if k + 1 < len(m) else 1e9
            if min(gl, gr) < 45:
                if gl <= gr:
                    m[k - 1][1] = m[k][1]
                else:
                    m[k + 1][0] = m[k][0]
                m.pop(k)
                continue
        k += 1
    for s in m:
        phr.append({"s": round(s[0] / 100, 2), "e": round(s[1] / 100, 2)})


def tx(p):
    a, b = max(0, p["s"] - 0.08), p["e"] + 0.08
    buf = io.BytesIO()
    wavfile.write(buf, sr, (x[int(a * sr): int(b * sr)] * 32767).astype(np.int16))
    for _ in range(4):
        r = requests.post("https://api.sarvam.ai/speech-to-text", headers={"api-subscription-key": key},
                          files={"file": ("p.wav", buf.getvalue(), "audio/wav")},
                          data={"model": "saaras:v3", "mode": "translit", "language_code": "kn-IN"}, timeout=120)
        if r.status_code == 200:
            return r.json().get("transcript", "")
    return "<<ERR " + r.text[:120] + ">>"


with ThreadPoolExecutor(4) as ex:
    texts = list(ex.map(tx, phr))
for p, t in zip(phr, texts):
    p["text"] = t
json.dump(phr, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for i, p in enumerate(phr):
    print(f"#{i:3d} {p['s']:7.2f}-{p['e']:7.2f} ({p['e']-p['s']:4.1f}) | {p['text']}")
