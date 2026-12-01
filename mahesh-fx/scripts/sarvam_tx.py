"""Chunk a 16 kHz mono wav on pauses (<=28 s) and transcribe each chunk with Sarvam saaras:v3.
usage: python sarvam_tx.py audio16k.wav outdir [mode] [lang]
key comes from env SARVAM_API_KEY (never written to disk)."""
import sys, os, json, io, time
import numpy as np, requests
from scipy.io import wavfile

wav, outdir = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "translit"
lang = sys.argv[4] if len(sys.argv) > 4 else "kn-IN"
key = os.environ["SARVAM_API_KEY"]
os.makedirs(outdir, exist_ok=True)

sr, x = wavfile.read(wav)
x = x.astype(np.float32) / 32768.0
hop = int(sr * 0.02)
n = len(x) // hop
rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
db = 20 * np.log10(rms)
np.save(os.path.join(outdir, "energy_db.npy"), db)

# chunk boundaries: end each chunk at the quietest 300 ms window in the last 10 s before 28 s
MAX, WIN = 28.0, 10.0
bounds = [0.0]
total = len(x) / sr
while total - bounds[-1] > MAX:
    a = bounds[-1] + MAX - WIN
    b = bounds[-1] + MAX
    fa, fb = int(a / 0.02), int(b / 0.02)
    seg = np.convolve(db[fa:fb], np.ones(15) / 15, mode="same")
    cut = (fa + int(np.argmin(seg))) * 0.02
    bounds.append(round(cut, 2))
bounds.append(total)

chunks = []
for i in range(len(bounds) - 1):
    a, b = bounds[i], bounds[i + 1]
    path = os.path.join(outdir, f"chunk_{i:03d}.json")
    if os.path.exists(path):
        chunks.append(json.load(open(path, encoding="utf-8")))
        continue
    buf = io.BytesIO()
    wavfile.write(buf, sr, (x[int(a * sr): int(b * sr)] * 32767).astype(np.int16))
    for attempt in range(4):
        r = requests.post(
            "https://api.sarvam.ai/speech-to-text",
            headers={"api-subscription-key": key},
            files={"file": (f"c{i}.wav", buf.getvalue(), "audio/wav")},
            data={"model": "saaras:v3", "mode": mode, "language_code": lang, "with_timestamps": "true"},
            timeout=120,
        )
        if r.status_code == 200:
            break
        print("retry", i, r.status_code, r.text[:300], flush=True)
        time.sleep(3)
    r.raise_for_status()
    d = r.json()
    d["offset"], d["end"] = a, b
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chunks.append(d)
    print(f"{a:7.2f}-{b:7.2f} | {d.get('transcript','')}", flush=True)

with open(os.path.join(outdir, f"transcript_{mode}.txt"), "w", encoding="utf-8") as f:
    for d in chunks:
        ts = d.get("timestamps") or {}
        ws = ts.get("words") or [d.get("transcript", "")]
        st = ts.get("start_time_seconds") or [0]
        en = ts.get("end_time_seconds") or [d["end"] - d["offset"]]
        for w, s, e in zip(ws, st, en):
            f.write(f"{d['offset']+s:7.2f}-{d['offset']+e:7.2f} | {w}\n")
print("DONE", len(chunks))
