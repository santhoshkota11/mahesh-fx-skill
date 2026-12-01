# Set up a MAHESH FX reel after the cut is built.
# usage: new_film.sh <project dir> <film name> <work dir> <prefix> <duration seconds>
#   e.g. new_film.sh "$PROJECT" smc-idm work/r6 idm_ 56
# Needs: <work>/<prefix>master.wav and <work>/<prefix>words.js (from build_edl.py).
set -e
MFX="$(cd "$(dirname "$0")/.." && pwd)"
SK="${CHITRAM:-$HOME/.claude/skills/chitram-film}"
P="$1"; N="$2"; W="$3"; X="$4"; D="$5"
cd "$P"
node "$SK/bin/init.mjs" "films/$N" --duration "$D" --size 1080x1920 --fps 30 >/dev/null
mkdir -p "films/$N/assets"
cp "$MFX/kit/series.css" "$MFX/kit/series.js" "$MFX/kit/noise.png" "films/$N/assets/"
cp "$MFX/template/film.html" "films/$N/index.html"
ENDIN=$(python -c "print(round($D-3.6,2))"); sed -i "s/__DURATION__/$D/g; s/__TITLE__/$N/g; s/__ENDIN__/$ENDIN/g; s/__S1OUT__/3/g" "films/$N/index.html"
python "$MFX/scripts/music_bed.py" "$MFX/music/do_i_clench_my_fists.music.json" "$MFX/music/track48.wav" "films/$N/assets" "$D" >/dev/null
python "$MFX/scripts/mix.py" "$W/${X}master.wav" "films/$N/assets/bed.wav" "films/$N/assets/mix.wav" "$D"
cp "$W/${X}words.js" "films/$N/assets/words.js"
echo "ready: films/$N  (now write the scenes in index.html, then screen_seq.py for chart moments)"
