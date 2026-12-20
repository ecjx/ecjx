"""Render the profile banner, a terminal typing a few commands, as a looping GIF.

Run: uv run --no-project --with pillow python make_banner.py banner.gif
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCALE = 2
WIDTH = 800
TITLE_BAR = 34
PAD_X, PAD_TOP, PAD_BOTTOM, LINE_H = 24, 22, 34, 30
FONT_SIZE = 18
FONT_DIR = Path.home() / "Library/Fonts"

BG = (13, 17, 23)
BAR = (22, 27, 34)
BORDER = (48, 54, 61)
PROMPT = (126, 231, 135)
COMMAND = (230, 237, 243)
OUTPUT = (139, 148, 158)
TITLE = (110, 118, 129)
DOTS = [(255, 95, 86), (255, 189, 46), (39, 201, 63)]

TYPE_MS, BLINK_MS, OUTPUT_PAUSE_MS, END_BLINKS = 70, 530, 350, 8
SESSION = [
    ("whoami", "edwin"),
    ("cat ~/.plan", "games that crash, and tools that tell me why"),
    ("head ~/.goal", "shipping games eventually. building tools until then."),
]
# Each command takes two rows, its line and its output, then one more for the idle prompt.
HEIGHT = TITLE_BAR + PAD_TOP + LINE_H * 2 * len(SESSION) + PAD_BOTTOM
PROMPT_TEXT = "❯ "


def font(name):
    return ImageFont.truetype(str(FONT_DIR / name), FONT_SIZE * SCALE)


REGULAR = font("CommitMonoNerdFontMono-Regular.otf")
BOLD = font("CommitMonoNerdFontMono-Bold.otf")


def s(v):
    return v * SCALE


def render(lines, cursor_line, cursor_col_text, cursor_on):
    """lines: list of (kind, text); kind is 'cmd' or 'out'."""
    img = Image.new("RGB", (s(WIDTH), s(HEIGHT)), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, s(WIDTH) - 1, s(TITLE_BAR)], fill=BAR)
    d.line([0, s(TITLE_BAR), s(WIDTH), s(TITLE_BAR)], fill=BORDER, width=SCALE)
    d.rectangle([0, 0, s(WIDTH) - 1, s(HEIGHT) - 1], outline=BORDER, width=SCALE)
    for i, colour in enumerate(DOTS):
        cx, cy, r = s(20 + i * 20), s(TITLE_BAR // 2), s(6)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    title = "ecjx — zsh"
    tw = d.textlength(title, font=REGULAR)
    d.text(((s(WIDTH) - tw) / 2, s(TITLE_BAR // 2)), title, font=REGULAR, fill=TITLE, anchor="lm")

    y0 = s(TITLE_BAR + PAD_TOP)
    for row, (kind, text) in enumerate(lines):
        y = y0 + s(row * LINE_H)
        x = s(PAD_X)
        if kind == "cmd":
            d.text((x, y), PROMPT_TEXT, font=BOLD, fill=PROMPT, anchor="lm")
            x += d.textlength(PROMPT_TEXT, font=BOLD)
            d.text((x, y), text, font=REGULAR, fill=COMMAND, anchor="lm")
        else:
            d.text((x, y), text, font=REGULAR, fill=OUTPUT, anchor="lm")
    if cursor_on:
        y = y0 + s(cursor_line * LINE_H)
        x = s(PAD_X) + d.textlength(PROMPT_TEXT, font=BOLD) + d.textlength(cursor_col_text, font=REGULAR)
        cw = d.textlength("M", font=REGULAR)
        d.rectangle([x, y - s(10), x + cw, y + s(10)], fill=COMMAND)
    return img


def build():
    frames = []
    lines = []

    def add(ms, cursor_line, typed, on=True):
        frames.append((render(lines, cursor_line, typed, on), ms))

    for command, output in SESSION:
        row = len(lines)
        lines.append(("cmd", ""))
        add(BLINK_MS, row, "")
        add(BLINK_MS, row, "", on=False)
        for n in range(1, len(command) + 1):
            lines[row] = ("cmd", command[:n])
            add(TYPE_MS, row, command[:n])
        add(OUTPUT_PAUSE_MS, row, command)
        lines.append(("out", output))
    row = len(lines)
    lines.append(("cmd", ""))
    for i in range(END_BLINKS):
        add(BLINK_MS, row, "", on=(i % 2 == 0))
    return frames


def main(out_path):
    frames = build()
    palette_source = frames[-1][0].quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    indexed = [img.quantize(palette=palette_source, dither=Image.Dither.NONE) for img, _ in frames]
    indexed[0].save(out_path, save_all=True, append_images=indexed[1:], duration=[ms for _, ms in frames],
                    loop=0, optimize=True, disposal=1)


if __name__ == "__main__":
    main(sys.argv[1])
