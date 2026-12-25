# usage: bash record.sh OUT_FOLDER   (Linux, with Node, xdotool, PulseAudio and PyQt6 WebEngine)
export QTWEBENGINE_DISABLE_SANDBOX=1 QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu"
npx -y @clipy/cli@0.26.0 record --local --virtual-display --width 1280 --height 720 --mic --max 1500 --out $1 --json < /dev/null > $1.log 2>&1 &
R=$!
for i in $(seq 40); do D=$(ps -eo args | grep -o '^[^ ]*Xvfb :[0-9]*' | grep -o ':[0-9]*' | tail -1); [ -n "$D" ] && break; sleep .5; done
sleep 3; echo "display $D"
DISPLAY=$D python3 review.py --log $1-clicks.json > $1-review.log 2>&1
echo "review exit $?"
sleep 2; N=$(pgrep -f 'clipy.*record --local' | tail -1); kill -TERM $N; wait $R; echo "record exit $?"
