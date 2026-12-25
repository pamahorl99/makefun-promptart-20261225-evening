#!/usr/bin/env python3
"""Render 1promptart.mp4: a shared painting growing one prompt at a time.

720x1280 (9:16), 24 fps, 24 seconds. Frames are drawn with PIL and piped
to ffmpeg (H.264 + a quiet AAC pad). Each scene element arrives labelled
as somebody's daily prompt, mirroring how 1 Prompt Art itself works: one
shared artwork, one prompt per person per day, an image AI paints each
prompt into the whole picture, and every stage stays saved as a moment.
"""

import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 720, 1280, 24, 24
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(t):
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def centered(draw, y, text, fnt, fill, alpha=255):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill + (alpha,))


def wrap(draw, text, fnt, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


# (start_second, prompt_label) — one new element per prompt
PROMPTS = [
    (3.0, 'prompt: "a golden sun"'),
    (6.0, 'prompt: "green rolling hills"'),
    (9.0, 'prompt: "one tall tree"'),
    (12.0, 'prompt: "stars over the valley"'),
    (15.0, 'prompt: "a river of light"'),
]


def frame(t):
    img = Image.new("RGB", (W, H), (16, 14, 32))
    d = ImageDraw.Draw(img, "RGBA")

    # Canvas panel the painting lives on.
    cx0, cy0, cx1, cy1 = 60, 300, W - 60, 980
    sky_top = mix((38, 34, 74), (64, 110, 190), ease((t - 3) / 3))
    sky_bot = mix((52, 44, 92), (196, 222, 245), ease((t - 3) / 3))
    for y in range(cy0, cy1):
        d.line([(cx0, y), (cx1, y)], fill=mix(sky_top, sky_bot, (y - cy0) / (cy1 - cy0)))

    def appear(start):
        return ease((t - start) / 1.6)

    # Sun (prompt 1) rising into the top-right of the canvas.
    a = appear(3.0)
    if a > 0:
        sx, sy = 520, lerp(560, 430, a)
        r = 62 * (0.6 + 0.4 * a)
        for rr, alpha in [(r * 1.9, 40), (r * 1.45, 70), (r, 255)]:
            d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 205, 80, int(alpha * a)))

    # Hills (prompt 2) sweeping up from the bottom.
    a = appear(6.0)
    if a > 0:
        for base, col, amp in [(800, (74, 160, 92), 70), (880, (46, 128, 70), 55)]:
            pts = [(cx0, cy1)]
            for x in range(cx0, cx1 + 1, 12):
                y = base + amp * math.sin((x - cx0) / 150.0 + base) - (1 - a) * -160
                pts.append((x, lerp(cy1, y, a)))
            pts.append((cx1, cy1))
            d.polygon(pts, fill=col + (255,))

    # Tree (prompt 3) growing on the left hill.
    a = appear(9.0)
    if a > 0:
        tx, ground = 205, 905
        trunk_h = 190 * a
        d.rectangle([tx - 13, ground - trunk_h, tx + 13, ground], fill=(96, 62, 38, 255))
        for dx, dy, r in [(0, -235, 88), (-62, -185, 62), (62, -185, 62), (0, -160, 70)]:
            rr = r * a
            cy = ground + dy * a
            d.ellipse([tx + dx * a - rr, cy - rr, tx + dx * a + rr, cy + rr],
                      fill=(38, 140, 74, 235))

    # Stars (prompt 4) twinkling in the upper sky.
    a = appear(12.0)
    if a > 0:
        for i in range(46):
            x = cx0 + 24 + (i * 137) % (cx1 - cx0 - 48)
            y = cy0 + 22 + (i * 89) % 300
            tw = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7)
            r = 3.2 * a * tw + 0.8
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 200, int(230 * a)))

    # River (prompt 5): a light ribbon winding through the hills.
    a = appear(15.0)
    if a > 0:
        pts_l, pts_r = [], []
        steps = 40
        for i in range(steps + 1):
            p = i / steps
            if p > a:
                break
            y = lerp(800, cy1, p)
            x = 400 + 120 * math.sin(p * 5.2)
            half = lerp(10, 46, p)
            pts_l.append((x - half, y))
            pts_r.append((x + half, y))
        if len(pts_l) > 1:
            d.polygon(pts_l + pts_r[::-1], fill=(120, 200, 240, 225))

    # Flowers dotted on the near hill once the river is in.
    a = appear(16.2)
    if a > 0:
        for i in range(26):
            x = cx0 + 30 + (i * 149 + 37) % (cx1 - cx0 - 60)
            y = 898 + (i * 97 + 13) % 68
            col = [(255, 120, 160), (255, 210, 90), (200, 160, 255)][i % 3]
            r = 6 * a
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))

    # Canvas frame.
    d.rounded_rectangle([cx0 - 8, cy0 - 8, cx1 + 8, cy1 + 8], radius=18,
                        outline=(240, 226, 190, 255), width=7)

    # Headline: hook first, then the idea, then the invitation.
    if t < 3.0:
        centered(d, 96, "One painting.", font(BOLD, 64), (255, 255, 255))
        centered(d, 176, "Everyone paints it.", font(BOLD, 64), (255, 205, 80))
        centered(d, 1030, "A blank canvas, waiting", font(REG, 38), (220, 218, 240))
        centered(d, 1082, "for its first prompt...", font(REG, 38), (220, 218, 240))
    elif t < 18.0:
        centered(d, 96, "1 Prompt Art", font(BOLD, 66), (255, 255, 255))
        centered(d, 182, "one shared artwork", font(REG, 40), (255, 205, 80))
        label = [p for s, p in PROMPTS if t >= s][-1]
        fade = clamp01((t - [s for s, _ in PROMPTS if t >= s][-1]) / 0.5)
        centered(d, 1030, label, font(BOLD, 40), (255, 255, 255), int(255 * fade))
        centered(d, 1096, "painted into the whole picture", font(REG, 34),
                 (220, 218, 240), int(255 * fade))
    elif t < 21.0:
        centered(d, 96, "One prompt a day,", font(BOLD, 58), (255, 255, 255))
        centered(d, 172, "from anyone.", font(BOLD, 58), (255, 205, 80))
        for i, line in enumerate(wrap(d, "Every stage stays saved as its own moment.",
                                      font(REG, 38), W - 140)):
            centered(d, 1030 + i * 52, line, font(REG, 38), (220, 218, 240))
    else:
        centered(d, 96, "Add your prompt", font(BOLD, 62), (255, 255, 255))
        centered(d, 176, "today.", font(BOLD, 62), (255, 205, 80))
        centered(d, 1030, "1prompt.art", font(BOLD, 56), (140, 220, 255))
        centered(d, 1110, "#1PromptArt", font(REG, 38), (220, 218, 240))

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "1promptart.mp4"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-",
        "-f", "lavfi", "-i", "sine=frequency=262:duration=24",
        "-f", "lavfi", "-i", "sine=frequency=330:duration=24",
        "-f", "lavfi", "-i", "sine=frequency=392:duration=24",
        "-filter_complex",
        "[1:a][2:a][3:a]amix=inputs=3,volume=0.05,afade=t=in:d=1.5,"
        "afade=t=out:st=22:d=2[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-c:a", "aac", "-b:a", "96k", "-t", str(DUR), "-movflags", "+faststart",
        out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(FPS * DUR):
        proc.stdin.write(frame(n / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed with code {proc.returncode}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
