# usage: render_parts.sh <film dir> <name> <duration>
SK="${CHITRAM:-$HOME/.claude/skills/chitram-film}"; export NODE_PATH="${NODE_PATH:-D:\tools\node-render\node_modules}"
export FFMPEG="${FFMPEG:-$(python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")}"
cd "$1"; mkdir -p out; rm -f out/p*.mp4; D=$3; n=0; a=0; : > out/parts.txt
while python -c "import sys; sys.exit(0 if $a < $D - 0.01 else 1)"; do
  n=$((n+1)); b=$(python -c "print(min($a+15,$D))")
  for try in 1 2 3; do node "$SK/bin/render.mjs" . --workers 1 --crf 16 --no-audio --from $a --to $b --out out/p$n.mp4 > out/p$n.log 2>&1; grep -q "Done:" out/p$n.log && break; done
  echo "file 'p$n.mp4'" >> out/parts.txt; a=$b
done
"$FFMPEG" -v error -y -f concat -safe 0 -i out/parts.txt -i assets/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest out/raw.mp4
python "$SK/tools/shortform/sf.py" finish out/raw.mp4 out/$2.mp4 2>&1 | tail -1
"$FFMPEG" -v error -y -i out/$2.mp4 -vf "select='not(mod(n\,75))',scale=180:-1,tile=12x2" -frames:v 1 out/strip.jpg
