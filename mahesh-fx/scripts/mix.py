"""Voice-first mix: polished voice on top, music bed side-chain ducked under it, -14 LUFS / -1 dBTP.
usage: python mix.py master.wav bed.wav out.wav duration"""
import sys, subprocess, re, json

def _ff():
    import os, shutil
    if os.environ.get("FFMPEG") and os.path.isfile(os.environ["FFMPEG"]): return os.environ["FFMPEG"]
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return shutil.which("ffmpeg") or "ffmpeg"
FF = _ff()
voice, bed, out, D = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])


def lufs(path, af=""):
    r = subprocess.run([FF, "-hide_banner", "-i", path, "-af", (af + "," if af else "") + "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


VCHAIN = ("highpass=f=75:poles=2,equalizer=f=250:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=1.0:g=2.2,"
          "acompressor=threshold=-24dB:ratio=3:attack=6:release=140:makeup=2dB,"
          "deesser=i=0.35:m=0.5:f=0.5,alimiter=limit=0.95:level=disabled")
tmpv = out.replace(".wav", "_voice.wav")
subprocess.run([FF, "-v", "error", "-y", "-i", voice, "-af", f"{VCHAIN},apad=whole_dur={D}", "-ar", "48000", "-ac", "2", tmpv], check=True)
gv = -16.0 - lufs(tmpv)
gb = -27.0 - lufs(bed)
fc = (f"[0:a]volume={gv:.2f}dB,asplit=2[v][sc];"
      f"[1:a]volume={gb:.2f}dB[b];"
      f"[b][sc]sidechaincompress=threshold=0.02:ratio=5:attack=25:release=420:makeup=1[bd];"
      f"[v][bd]amix=inputs=2:normalize=0:duration=first[m]")
pre = out.replace(".wav", "_pre.wav")
subprocess.run([FF, "-v", "error", "-y", "-i", tmpv, "-i", bed, "-filter_complex", fc, "-map", "[m]",
                "-t", str(D), "-ar", "48000", pre], check=True)
# two-pass loudnorm
r = subprocess.run([FF, "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
blob = r.stderr[r.stderr.rfind("{"):]
m = json.loads(blob[:blob.find("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run([FF, "-v", "error", "-y", "-i", pre, "-af", ln, "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
print(f"voice gain {gv:+.1f} dB, bed gain {gb:+.1f} dB, final {lufs(out):.1f} LUFS")
