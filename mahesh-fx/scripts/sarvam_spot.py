import sys, os, io, requests, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read(sys.argv[1])
for r in sys.argv[2:]:
    a, b = map(float, r.split("-"))
    buf = io.BytesIO(); wavfile.write(buf, sr, x[int(a*sr):int(b*sr)])
    for mode in ("translit", "transcribe"):
        q = requests.post("https://api.sarvam.ai/speech-to-text", headers={"api-subscription-key": os.environ["SARVAM_API_KEY"]},
            files={"file": ("p.wav", buf.getvalue(), "audio/wav")}, data={"model": "saaras:v3", "mode": mode, "language_code": "kn-IN"}, timeout=120)
        print(f"{r} [{mode}] {q.json().get('transcript')}")
