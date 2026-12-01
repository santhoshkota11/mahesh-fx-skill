import sys, os, io, json, time, requests, numpy as np
from scipy.io import wavfile
wav, pj = sys.argv[1], sys.argv[2]
P = json.load(open(pj, encoding="utf-8")); sr, x = wavfile.read(wav)
for i, p in enumerate(P):
    if not p["text"].startswith("<<ERR"): continue
    a, b = max(0, p["s"] - .08), p["e"] + .08
    buf = io.BytesIO(); wavfile.write(buf, sr, x[int(a*sr):int(b*sr)])
    for k in range(6):
        try:
          r = requests.post("https://api.sarvam.ai/speech-to-text", headers={"api-subscription-key": os.environ["SARVAM_API_KEY"]},
            files={"file": ("p.wav", buf.getvalue(), "audio/wav")}, data={"model": "saaras:v3", "mode": "translit", "language_code": "kn-IN"}, timeout=120)
        except Exception as e:
          time.sleep(3 + k * 2); continue
        if r.status_code == 200: p["text"] = r.json().get("transcript", ""); break
        time.sleep(2 + k * 2)
    json.dump(P, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"#{i:3d} {p['s']:7.2f}-{p['e']:7.2f} | {p['text']}", flush=True); time.sleep(.6)
json.dump(P, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
