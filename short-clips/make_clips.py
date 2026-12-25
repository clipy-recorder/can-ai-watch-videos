#!/usr/bin/env python3
"""Draw the six test clips, with sound, from a seed.

    python make_clips.py                      # the published set (seed 1), into clips/
    python make_clips.py --seed 42 --out my   # a fresh set with other answers

The same seed gives the same questions and the same answers. A new seed moves
the times, names, counts and positions, so an AI can't have seen the answers.
Needs Python 3.10+, ffmpeg, and: pip install pillow numpy
"""
import argparse
import json
import math
import random
import subprocess
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS, SS = 1280, 720, 30, 2      # drawn at twice the size, then reduced
RATE = 22050

INK = (43, 45, 66)
CREAM = (252, 246, 235)
WHITE = (255, 255, 255)


# ---------- small drawing helpers (coordinates are in 1280 x 720) ----------
class Pen:
    def __init__(self, background):
        self.img = Image.new("RGB", (W * SS, H * SS), background)
        self.d = ImageDraw.Draw(self.img)

    def box(self, x0, y0, x1, y1, fill, r=0, outline=None, width=0):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill, outline, width * SS)

    def oval(self, cx, cy, rx, ry, fill):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill)

    def poly(self, points, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in points], fill)

    def line(self, points, fill, width):
        self.d.line([(x * SS, y * SS) for x, y in points], fill, int(width * SS), joint="curve")

    def text(self, x, y, s, size, fill=INK, anchor="mm"):
        self.d.text((x * SS, y * SS), s, fill, ImageFont.load_default(size * SS), anchor=anchor)

    def frame(self):
        return self.img.resize((W, H), Image.LANCZOS).tobytes()


def ease(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


# ---------- clip 1: who takes the cookies, and when ----------
ANIMALS = ["cat", "dog", "rabbit", "pig"]
SKIN = {"cat": (138, 146, 164), "dog": (176, 122, 76), "rabbit": (240, 236, 230), "pig": (246, 170, 178)}


def animal(p, kind, x, y):
    c = SKIN[kind]
    dark = tuple(int(v * 0.78) for v in c)
    if kind == "cat":
        p.poly([(x - 44, y - 62), (x - 40, y - 118), (x - 8, y - 84)], c)
        p.poly([(x + 44, y - 62), (x + 40, y - 118), (x + 8, y - 84)], c)
        p.line([(x + 40, y + 48), (x + 74, y + 30), (x + 70, y - 6)], dark, 12)
    if kind == "rabbit":
        for s in (-1, 1):
            p.oval(x + s * 20, y - 122, 13, 46, c)
            p.oval(x + s * 20, y - 118, 6, 32, (246, 190, 196))
    if kind == "pig":
        p.poly([(x - 44, y - 66), (x - 46, y - 104), (x - 12, y - 86)], dark)
        p.poly([(x + 44, y - 66), (x + 46, y - 104), (x + 12, y - 86)], dark)
    p.oval(x, y + 22, 50, 52, c)          # body
    p.oval(x, y - 48, 50, 44, c)          # head
    if kind == "dog":
        p.oval(x - 50, y - 44, 15, 36, dark)
        p.oval(x + 50, y - 44, 15, 36, dark)
    for s in (-1, 1):
        p.oval(x + s * 18, y - 56, 6, 7, INK)
        p.oval(x + s * 22, y + 70, 19, 11, dark)
    if kind == "pig":
        p.oval(x, y - 36, 17, 12, dark)
        p.oval(x - 6, y - 36, 3, 4, INK)
        p.oval(x + 6, y - 36, 3, 4, INK)
    else:
        p.oval(x, y - 40, 7, 5, INK if kind != "rabbit" else (230, 130, 140))
    if kind == "cat":
        for s in (-1, 1):
            p.line([(x + s * 16, y - 36), (x + s * 42, y - 40)], INK, 2)
            p.line([(x + s * 16, y - 32), (x + s * 42, y - 28)], INK, 2)


def clip_cookies(rng):
    length = 24
    order = ANIMALS[:]
    rng.shuffle(order)
    home = {a: 190 + 300 * i for i, a in enumerate(order)}
    thief = rng.choice(ANIMALS)
    others = [a for a in ANIMALS if a != thief]
    rng.shuffle(others)
    visits = [others[0], thief, others[1]]        # one looks before, one looks after
    if rng.random() < 0.5:
        visits = [others[0], others[1], thief]
    start = [rng.uniform(1.5, 3.0)]
    for _ in visits[1:]:
        start.append(start[-1] + rng.uniform(6.0, 7.0))
    taken = start[visits.index(thief)] + 2.0

    def draw(t):
        p = Pen((226, 238, 240))
        p.box(0, 520, W, H, (214, 190, 160))
        p.box(90, 70, 330, 260, WHITE, 8)
        p.box(102, 82, 318, 248, (168, 212, 236), 4)
        p.line([(210, 82), (210, 248)], WHITE, 8)
        p.box(470, 300, 810, 322, (150, 98, 62), 8)       # table
        p.box(500, 322, 522, 470, (128, 82, 52))
        p.box(758, 322, 780, 470, (128, 82, 52))
        p.oval(640, 296, 84, 13, WHITE)
        p.oval(640, 293, 60, 8, (232, 232, 238))
        if t < taken:
            for i in range(3):
                x = 604 + 36 * i
                p.oval(x, 280, 21, 15, (204, 146, 84))
                for dx, dy in ((-8, -3), (4, -6), (7, 4), (-3, 5)):
                    p.oval(x + dx, 280 + dy, 3, 2.4, (92, 58, 40))
        for a in order:
            x, y = home[a], 600 + 3 * math.sin(2.2 * t + home[a])
            for v, s in zip(visits, start):
                if v == a and s <= t <= s + 4.4:
                    q = ease((t - s) / 1.5) if t < s + 2.2 else 1 - ease((t - s - 2.9) / 1.5)
                    side = -1 if home[a] < 640 else 1
                    tx, ty = 640 + side * 122, 372
                    x, y = x + (tx - x) * q, y + (ty - y) * q
                    y -= 14 * abs(math.sin(t * 9)) * (0 < q < 1)
            animal(p, a, x, y)
        return p.frame()

    return {
        "length": length, "draw": draw, "sound": None, "title": "The cookie thief",
        "tests": "Seeing one event, and when it happens",
        "question": "One of the animals takes the cookies. Which animal is it, and at what time in the video does it take them?",
        "answer": f"The {thief}, at {int(taken) // 60}:{int(taken) % 60:02d}",
        "accept": f"The {thief}, and a time or range within 2 seconds of {taken:.1f} s",
        "guess": "1 in 4 for the animal alone",
    }


# ---------- clip 2: a word shown for a third of a second ----------
WORDS = ["LEMON", "ROCKET", "PIANO", "TIGER", "CASTLE", "BANANA", "WINDOW", "GARDEN", "PIRATE", "VIOLIN"]


def clip_flash(rng):
    length = 20
    word = rng.choice(WORDS)
    at = round(rng.uniform(6, 15)) + 0.35        # between whole seconds, on purpose
    shown = 0.3

    def draw(t):
        p = Pen(CREAM)
        p.box(190, 90, 1090, 530, (120, 84, 56), 16)
        p.box(212, 112, 1068, 508, (44, 84, 72), 6)
        p.box(560, 530, 720, 546, (150, 108, 74), 4)
        if at <= t < at + shown:
            p.text(640, 310, word, 120, WHITE)
        a = 2 * math.pi * t / 60 * 6             # a clock, so that something always moves
        p.oval(1180, 130, 58, 58, INK)
        p.oval(1180, 130, 50, 50, WHITE)
        p.line([(1180, 130), (1180 + 38 * math.sin(a), 130 - 38 * math.cos(a))], (220, 90, 70), 5)
        p.oval(1180, 130, 5, 5, INK)
        p.box(0, 640, W, H, (222, 200, 172))
        return p.frame()

    return {
        "length": length, "draw": draw, "sound": None, "title": "The flash",
        "tests": "Catching something shown for 0.3 seconds",
        "question": "A word flashes on the board for less than half a second. What is the word?",
        "answer": word, "accept": f"{word}, in any capitals",
        "guess": "Close to none",
        "details": {"shown_from": at, "shown_for": shown},
    }


# ---------- clip 3: the cup game ----------
def clip_cups(rng):
    names = ["left", "middle", "right"]
    first = place = rng.randrange(3)
    while place == first:                         # the ball never ends where it began
        swaps, place = [], first
        while len(swaps) < 7:
            pair = rng.choice([(0, 1), (1, 2), (0, 2)])
            if not swaps or pair != swaps[-1]:
                swaps.append(pair)
        for a, b in swaps:
            place = b if place == a else a if place == b else place
    begin, each = 3.2, 0.85
    length = math.ceil(begin + each * len(swaps) + 2)
    slot = [350, 640, 930]

    def draw(t):
        p = Pen((34, 87, 82))
        p.box(0, 500, W, H, (128, 78, 52))
        p.box(0, 500, W, 516, (156, 98, 66))
        at = [0, 1, 2]                            # where each cup stands
        pos = [(slot[i], 0.0) for i in range(3)]
        for n, (a, b) in enumerate(swaps):
            q = (t - begin - n * each) / (each * 0.88)
            ca, cb = at.index(a), at.index(b)
            if q >= 1:
                at[ca], at[cb] = b, a
                pos[ca], pos[cb] = (slot[b], 0.0), (slot[a], 0.0)
                continue
            if q > 0:
                e, lift = ease(q), math.sin(math.pi * min(1, q))
                pos[ca] = (slot[a] + (slot[b] - slot[a]) * e, 46 * lift)
                pos[cb] = (slot[b] + (slot[a] - slot[b]) * e, -46 * lift)
            break
        up = 150 * (ease((t - 0.4) / 0.6) - ease((t - 2.1) / 0.7))
        if t < 3:
            p.oval(slot[first], 540, 30, 30, (232, 74, 74))
            p.oval(slot[first] - 9, 530, 8, 8, (250, 160, 160))
        for i in sorted(range(3), key=lambda k: pos[k][1]):
            x, dy = pos[i]
            y = 575 + dy - (up if i == first else 0)
            p.poly([(x - 62, y - 178), (x + 62, y - 178), (x + 88, y), (x - 88, y)], (242, 178, 62))
            p.oval(x, y, 88, 15, (242, 178, 62))
            p.oval(x, y - 178, 62, 11, (250, 206, 116))
            p.poly([(x - 80, y - 52), (x + 80, y - 52), (x + 84, y - 26), (x - 84, y - 26)], (222, 146, 40))
        return p.frame()

    return {
        "length": length, "draw": draw, "sound": None, "title": "The cup game",
        "tests": "Following movement from start to end",
        "question": "A ball is hidden under one of three identical cups, and then the cups are shuffled. At the end of the video, which cup is the ball under: left, middle or right?",
        "answer": names[place].capitalize(), "accept": f"{names[place].capitalize()}, as the viewer sees it",
        "guess": "1 in 3",
        "details": {"swaps": len(swaps), "started": names[first]},
    }


# ---------- clip 4: "this one is wrong" ----------
def load_voice(name):
    with wave.open(str(HERE / "assets" / "voice" / f"{name}.wav")) as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768


def mix(length, parts):
    out = np.zeros(int(length * RATE) + RATE)
    for at, samples in parts:
        i = int(at * RATE)
        out[i:i + len(samples)] += samples[: len(out) - i]
    out = out[: int(length * RATE)]
    return out / max(1.0, np.abs(out).max() / 0.9)


def clip_this_one(rng):
    labels = rng.sample(["Save", "Share", "Export", "Print", "Archive", "Rename", "Duplicate"], 4)
    order = [0, 1, 2, 3]
    rng.shuffle(order)
    wrong_turn = rng.randrange(1, 4)
    wrong = labels[order[wrong_turn]]
    fine = ["fine-1", "fine-2", "fine-3"]
    spot = [(400, 330), (880, 330), (400, 500), (880, 500)]
    first, gap = 1.6, 4.2
    parts = [(first + 0.35 + gap * n, load_voice("wrong" if n == wrong_turn else fine.pop(0))) for n in range(4)]
    length = 19

    def draw(t):
        p = Pen((232, 235, 242))
        p.box(140, 70, 1140, 650, WHITE, 18)
        p.box(140, 70, 1140, 130, (74, 86, 120), 18)
        p.box(140, 110, 1140, 130, (74, 86, 120))
        for i in range(3):
            p.oval(172 + 26 * i, 100, 8, 8, (166, 176, 204))
        p.text(640, 101, "Holiday photos", 24, WHITE)
        p.text(640, 196, "What do you want to do?", 36)
        for label, (x, y) in zip(labels, spot):
            p.box(x - 190, y - 52, x + 190, y + 52, (78, 112, 214), 14)
            p.text(x, y, label, 34, WHITE)
        stops = [(640, 610)] + [(spot[o][0] + 60, spot[o][1] + 14) for o in order]
        x, y = stops[0]
        for n in range(4):
            q = ease((t - (first + gap * n - 0.9)) / 0.9)
            x, y = x + (stops[n + 1][0] - x) * q, y + (stops[n + 1][1] - y) * q
        x, y = x + 2 * math.sin(3 * t), y + 2 * math.cos(2.3 * t)
        arrow = [(0, 0), (0, 40), (10, 31), (17, 47), (25, 43), (18, 28), (31, 28)]
        p.poly([(x + 1.2 * a - 3, y + 1.2 * b - 5) for a, b in [(0, -2), (0, 45), (12, 36), (18, 51), (32, 45), (25, 33), (40, 33)]], WHITE)
        p.poly([(x + 1.2 * a, y + 1.2 * b) for a, b in arrow], (20, 22, 30))
        return p.frame()

    return {
        "length": length, "draw": draw, "sound": mix(length, parts), "title": "This one is wrong",
        "tests": "Matching what is said with what is pointed at",
        "question": "The speaker says that one of the buttons is wrong. Which button is it?",
        "answer": wrong, "accept": f"The {wrong} button",
        "guess": "1 in 4",
        "details": {"order": [labels[o] for o in order]},
    }


# ---------- clip 5: only the sound changes ----------
def bell():
    t = np.arange(int(1.3 * RATE)) / RATE
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
               ((1046.5, 0.5, 4), (2093, 0.22, 6), (3150, 0.1, 9)))
    return 0.6 * ring * np.minimum(1, t / 0.004)


def knock(rng):
    t = np.arange(int(0.16 * RATE)) / RATE
    noise = np.array([rng.uniform(-1, 1) for _ in t])
    noise = np.convolve(noise, np.ones(14) / 14, "same")
    return (0.9 * np.sin(2 * np.pi * 145 * t) + 1.2 * noise) * np.exp(-t * 38) * 0.8


def clip_bell(rng):
    rings, knocks = rng.randint(4, 8), rng.randint(2, 4)
    events = ["ring"] * rings + ["knock"] * knocks
    while True:
        rng.shuffle(events)
        if events[0] == "ring":
            break
    parts, t = [], 1.5
    for e in events:
        parts.append((t, bell() if e == "ring" else np.concatenate([knock(rng), np.zeros(int(.05 * RATE)), knock(rng)])))
        t += rng.uniform(1.3, 2.4)
    length = math.ceil(t + 1)

    def draw(_t):
        p = Pen((196, 214, 206))
        p.box(0, 600, W, H, (150, 156, 150))
        p.box(470, 130, 810, 600, WHITE, 6)
        p.box(490, 150, 790, 600, (166, 62, 66), 4)
        for y in (185, 395):
            p.box(525, y, 755, y + 165, (146, 48, 54), 6)
        p.oval(764, 385, 13, 13, (236, 196, 92))
        p.box(860, 330, 906, 410, (240, 240, 236), 8)
        p.oval(883, 370, 13, 13, (236, 196, 92))
        p.box(540, 606, 740, 640, (110, 88, 66), 6)
        return p.frame()

    return {
        "length": length, "draw": draw, "still": True, "sound": mix(length, parts), "title": "The doorbell",
        "tests": "Hearing sounds that are not speech",
        "question": "How many times does the bell ring in this video?",
        "answer": str(rings), "accept": f"{rings}. The knocks don't count",
        "guess": "About 1 in 8",
        "details": {"order": events},
    }


# ---------- clip 6: count what crosses ----------
def duck(p, x, y, s):
    p.oval(x, y + 24, 62, 7, (120, 178, 208))
    p.poly([(x - s * 40, y), (x - s * 74, y - 26), (x - s * 30, y - 20)], (240, 186, 50))
    p.oval(x, y, 50, 28, (250, 206, 74))
    p.oval(x + s * 36, y - 36, 24, 23, (250, 206, 74))
    p.poly([(x + s * 56, y - 42), (x + s * 82, y - 32), (x + s * 56, y - 25)], (236, 122, 48))
    p.oval(x + s * 42, y - 42, 4, 4, INK)
    p.oval(x - s * 6, y - 2, 28, 14, (238, 184, 48))


def clip_ducks(rng):
    right, left = rng.randint(4, 7), rng.randint(2, 4)
    dirs = [1] * right + [-1] * left
    rng.shuffle(dirs)
    ducks, t = [], 0.5
    for d in dirs:
        lane = [300, 420, 540][len(ducks) % 3]    # neighbours never share a lane
        ducks.append((t, d, lane, rng.uniform(4.6, 5.6)))
        t += rng.uniform(1.7, 2.7)
    length = math.ceil(max(s + c for s, _, _, c in ducks) + 1)

    def draw(t):
        p = Pen((190, 226, 244))
        p.oval(230, 236, 330, 90, (134, 190, 120))
        p.oval(980, 240, 420, 110, (118, 178, 108))
        p.box(0, 220, W, H, (146, 200, 226))
        for i in range(9):
            y = 262 + 50 * i
            x = (i * 317 + 14 * math.sin(t + i)) % W
            p.line([(x, y), (x + 60, y)], (176, 218, 238), 4)
        for s, d, lane, cross in sorted(ducks, key=lambda k: k[2]):
            q = (t - s) / cross
            if 0 <= q <= 1:
                x = -90 + (W + 180) * q
                duck(p, x if d > 0 else W - x, lane + 4 * math.sin(4 * t + s), d)
        for i in range(8):
            x = 40 + i * 172
            p.line([(x, 720), (x + 6, 640)], (96, 150, 88), 7)
            p.oval(x + 6, 634, 8, 22, (126, 84, 54))
        return p.frame()

    return {
        "length": length, "draw": draw, "sound": None, "title": "The duck pond",
        "tests": "Counting over the whole video",
        "question": "How many ducks swim across from left to right in this video?",
        "answer": str(right), "accept": f"{right}. The ducks going the other way don't count",
        "guess": "About 1 in 8",
        "details": {"left_to_right": right, "right_to_left": left},
    }


CLIPS = [clip_cookies, clip_flash, clip_cups, clip_this_one, clip_bell, clip_ducks]


def encode(clip, path):
    silent = clip["sound"] is None
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    wav = path.with_suffix(".tmp.wav")
    if not silent:
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
            w.writeframes((clip["sound"] * 32767).astype(np.int16).tobytes())
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "96k", "-ar", "44100"]
    cmd += ["-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-map_metadata", "-1", "-movflags", "+faststart", str(path)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    same = clip["draw"](0) if clip.get("still") else None
    for n in range(int(clip["length"] * FPS)):
        ff.stdin.write(same or clip["draw"](n / FPS))
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f"ffmpeg failed on {path.name}")
    wav.unlink(missing_ok=True)


def make_one(seed, n, out, draw):
    clip = CLIPS[n - 1](random.Random(f"{seed}-{n}"))
    name = f"clip-{n}.mp4"
    if draw:
        encode(clip, Path(out) / name)
        print(name, f"{clip['length']} s", flush=True)
    return {"clip": n, "file": name, "has_sound": clip["sound"] is not None,
            **{k: v for k, v in clip.items() if k not in ("draw", "sound", "still")}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=str(HERE / "clips"))
    ap.add_argument("--only", type=int, help="draw one clip, 1 to 6")
    ap.add_argument("--answers-only", action="store_true", help="write answers.json, draw nothing")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:           # one clip per processor
        jobs = [pool.submit(make_one, a.seed, n, a.out, not a.answers_only and a.only in (None, n))
                for n in range(1, len(CLIPS) + 1)]
        sheet = {"seed": a.seed, "clips": [j.result() for j in jobs]}
    (out / "answers.json").write_text(json.dumps(sheet, indent=2) + "\n")


if __name__ == "__main__":
    main()
