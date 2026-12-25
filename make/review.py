#!/usr/bin/env python3
"""Open the site in a window, then act out script.py: move the real pointer, click, and talk.

Runs inside a recording session, on Linux with X11, xdotool and PulseAudio:

    bash record.sh OUT_FOLDER

Needs PyQt6 with QtWebEngine (Ubuntu: apt install python3-pyqt6.qtwebengine).
Pass --lines 6 to act out only the first six lines.
"""
import argparse
import json
import math
import random
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

from PyQt6.QtCore import QObject, Qt, QUrl, pyqtSignal
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication

import script

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--lines", type=int, default=len(script.LINES))
ap.add_argument("--log", help="write what was clicked, and when, to this file")
args = ap.parse_args()

app = QApplication(sys.argv[:1] + ["--no-sandbox"])
view = QWebEngineView()
view.setWindowFlag(Qt.WindowType.FramelessWindowHint)
view.setGeometry(0, 0, 1280, 720)


class Ask(QObject):
    run = pyqtSignal(str, object)
    done = pyqtSignal()


ask = Ask()
ask.run.connect(lambda js, back: view.page().runJavaScript(js, back))
ask.done.connect(app.quit)


def where(thing):
    """The middle of a thing on the page, in screen pixels."""
    got, box = threading.Event(), []
    js = (f"(()=>{{const e=document.getElementById({json.dumps(thing)});if(!e)return'';const r=e.getBoundingClientRect();"
          "return r.width?JSON.stringify([r.x,r.y,r.width,r.height]):''})()")
    ask.run.emit(js, lambda v: (box.append(v), got.set()))
    got.wait(5)
    if not box or not box[0]:
        raise SystemExit(f"{thing} is not on the page")
    x, y, w, h = json.loads(box[0])
    return x + min(w * 0.5, 260), y + h * 0.55


rng, at, start, log = random.Random(1), [640, 420], 0, []


def move(thing):
    x, y = where(thing)
    x, y = x + rng.uniform(-9, 9), y + rng.uniform(-5, 5)
    far = math.dist(at, (x, y))
    steps = max(6, int(far / 26))
    bend = rng.uniform(-0.12, 0.12) * far
    x0, y0 = at
    for i in range(1, steps + 1):                 # a slightly curved, slowing move, like a hand
        q = 1 - (1 - i / steps) ** 2
        off = bend * math.sin(math.pi * q) / max(far, 1)
        subprocess.run(["xdotool", "mousemove", str(int(x0 + (x - x0) * q - (y - y0) * off)),
                        str(int(y0 + (y - y0) * q + (x - x0) * off))], check=True)
        time.sleep(0.014)
    at[:] = [x, y]


def act(action):
    kind, thing = action
    move(thing)
    if kind == "click":
        time.sleep(0.15)
        subprocess.run(["xdotool", "mousedown", "1"], check=True)
        time.sleep(0.12)                          # a finger takes about this long
        subprocess.run(["xdotool", "mouseup", "1"], check=True)
        log.append({"t": round(time.time() - start, 2), "clicked": thing})


def perform():
    global start
    time.sleep(2)
    start = time.time()
    for n, (said, actions, quiet) in enumerate(script.LINES[: args.lines]):
        path, length, talk = HERE / "voice" / f"{n:02d}.wav", 0, None
        if said:
            with wave.open(str(path)) as w:
                length = w.getnframes() / w.getframerate()
        begun = time.time()
        if said:
            talk = subprocess.Popen(["paplay", str(path)])
        for a in actions:
            if a[0][0] == "@":                    # part of the way through the line
                time.sleep(max(0, begun + float(a[0][1:]) * length - 0.6 - time.time()))
                act(a[1])
            else:
                time.sleep(0.25)
                act(a)
        if talk:
            talk.wait()
        time.sleep(quiet * rng.uniform(0.85, 1.2))
    if args.log:
        Path(args.log).write_text(json.dumps(log, indent=1))
    ask.done.emit()


view.loadFinished.connect(lambda ok: threading.Thread(target=perform, daemon=True).start())
view.load(QUrl.fromLocalFile(str(HERE / "site" / "index.html")))
view.show()
app.exec()
