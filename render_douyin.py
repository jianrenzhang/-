#!/usr/bin/env python3
"""Render a 9:16 Douyin comedy short: programmer prompting AI as a 草台班子."""

from __future__ import annotations

import math
import os
import struct
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "output"
W, H = 1080, 1920
FPS = 30
DURATION = 38.0

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

BG = (11, 15, 20)
CARD = (21, 27, 36)
CARD2 = (28, 36, 48)
YELLOW = (255, 225, 74)
WHITE = (245, 247, 250)
MUTED = (156, 168, 184)
BLUE = (91, 140, 255)
GREEN = (61, 220, 151)
RED = (255, 90, 90)
ORANGE = (255, 164, 74)
BLACK = (8, 10, 14)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


F_TITLE = font(FONT_BD, 84)
F_HOOK = font(FONT_BD, 72)
F_BIG = font(FONT_BD, 62)
F_MED = font(FONT_BD, 48)
F_BODY = font(FONT_REG, 40)
F_SMALL = font(FONT_REG, 32)
F_TINY = font(FONT_REG, 28)
F_MONO = font(FONT_MONO, 32)
F_MONO_SM = font(FONT_MONO, 28)


def clamp(v: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, v))


def ease_out(t: float) -> float:
    t = clamp(t)
    return 1 - (1 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if para == "":
            lines.append("")
            continue
        cur = ""
        for ch in para:
            trial = cur + ch
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = ch
        if cur:
            lines.append(cur)
    return lines


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def draw_center(
    draw: ImageDraw.ImageDraw,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill=WHITE,
    stroke=4,
    stroke_fill=BLACK,
) -> int:
    tw, th = text_size(draw, text, fnt)
    x = (W - tw) // 2
    draw.text((x, y), text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return th


def draw_wrapped_center(
    draw: ImageDraw.ImageDraw,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    max_w: int,
    fill=WHITE,
    stroke=3,
    gap: int = 12,
) -> int:
    lines = wrap_text(draw, text, fnt, max_w)
    for line in lines:
        h = draw_center(draw, y, line, fnt, fill=fill, stroke=stroke)
        y += h + gap
    return y


def rounded_rect(draw: ImageDraw.ImageDraw, xy, r: int, fill, outline=None, width: int = 1) -> None:
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    # subtle top/bottom bars like a phone video
    draw.rectangle((0, 0, W, 18), fill=(255, 225, 74))
    draw.rectangle((0, H - 18, W, H), fill=(255, 225, 74))
    return img, draw


def draw_header(draw: ImageDraw.ImageDraw, tag: str) -> None:
    rounded_rect(draw, (48, 56, 420, 118), 28, (255, 225, 74))
    draw.text((72, 68), tag, font=F_SMALL, fill=BLACK)
    draw.text((700, 70), "提示词现场", font=F_TINY, fill=MUTED)


def typewriter(text: str, t: float, start: float, cps: float = 28.0) -> str:
    if t < start:
        return ""
    n = int((t - start) * cps)
    return text[: max(0, min(len(text), n))]


def chat_bubble(
    draw: ImageDraw.ImageDraw,
    y: int,
    who: str,
    text: str,
    mine: bool,
    max_w: int = 820,
) -> int:
    if not text:
        return y
    fnt = F_BODY
    pad_x, pad_y = 32, 24
    lines = wrap_text(draw, text, fnt, max_w - pad_x * 2)
    line_h = 54
    bh = pad_y * 2 + line_h * max(1, len(lines))
    bw = 0
    for line in lines:
        bw = max(bw, int(draw.textlength(line, font=fnt)))
    bw = min(max_w, max(220, bw + pad_x * 2))
    if mine:
        x1 = W - 56 - bw
        fill = (42, 78, 168)
        name_color = BLUE
        name_x = x1
    else:
        x1 = 56
        fill = (24, 64, 52)
        name_color = GREEN
        name_x = x1
    draw.text((name_x, y), who, font=F_TINY, fill=name_color)
    y += 36
    rounded_rect(draw, (x1, y, x1 + bw, y + bh), 28, fill)
    ty = y + pad_y - 4
    for line in lines:
        draw.text((x1 + pad_x, ty), line, font=fnt, fill=WHITE)
        ty += line_h
    return y + bh + 28


def scene_hook(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "程序员日常")
    a = ease_out((t - 0.0) / 0.45)
    y = int(lerp(520, 430, a))
    draw_center(draw, y, "给AI写提示词", F_TITLE, fill=YELLOW, stroke=6)
    if t > 0.7:
        draw_center(draw, y + 120, "表面：专业工程师", F_BIG, fill=WHITE, stroke=4)
    if t > 1.4:
        draw_center(draw, y + 220, "内里：草台班子班主", F_BIG, fill=ORANGE, stroke=4)
    if t > 2.2:
        rounded_rect(draw, (90, 980, 990, 1280), 32, CARD, outline=YELLOW, width=3)
        draw_wrapped_center(
            draw,
            1040,
            "需求还没看完\n提示词已经写了三百字",
            F_MED,
            820,
            fill=WHITE,
            stroke=0,
            gap=18,
        )
        draw_center(draw, 1400, "今天这场戏，导演是提示词", F_SMALL, fill=MUTED, stroke=0)
    return img


def scene_simple(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "第一版提示词")
    draw_center(draw, 160, "我只是想要一个按钮", F_MED, fill=YELLOW, stroke=3)
    y = 250
    local = t - 3.2
    y = chat_bubble(draw, y, "我", typewriter("帮我写个登录按钮", local, 0.05, 24), True)
    y = chat_bubble(
        draw,
        y,
        "AI",
        typewriter("好的。已为你生成企业级认证中台，\n含微服务、灰度发布与审计日志。", local, 0.9, 36),
        False,
    )
    if local > 2.6:
        y = chat_bubble(draw, y, "我", typewriter("？？？我只要一个能点的按钮", local, 2.6, 24), True)
    if local > 3.15:
        rounded_rect(draw, (80, 1480, 1000, 1680), 28, CARD, outline=ORANGE, width=3)
        draw_center(draw, 1540, "提示词还没发力，戏已经过了", F_MED, fill=ORANGE, stroke=0)
    return img


def scene_inflate(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "提示词膨胀中")
    draw_center(draw, 155, "开始角色扮演", F_MED, fill=YELLOW, stroke=3)
    local = t - 8.0
    prompt = (
        "你是一位拥有20年经验的资深架构师。\n"
        "请一步一步思考。\n"
        "不要幻觉。\n"
        "不要编造不存在的接口。\n"
        "如果你做错了，会有人今晚睡不着。"
    )
    shown = typewriter(prompt, local, 0.1, 42)
    rounded_rect(draw, (56, 250, 1024, 1180), 28, CARD, outline=(60, 72, 90), width=2)
    draw.text((88, 278), "prompt.txt", font=F_MONO_SM, fill=MUTED)
    lines = wrap_text(draw, shown + ("|" if int(t * 2) % 2 == 0 else ""), F_BODY, 880)
    y = 340
    for line in lines:
        draw.text((88, y), line, font=F_BODY, fill=WHITE)
        y += 52
    if local > 2.4:
        chat_bubble(draw, 1240, "AI", "收到。我将以最高专业标准完成。", False)
    if local > 3.2:
        rounded_rect(draw, (80, 1560, 1000, 1740), 28, CARD, outline=ORANGE, width=3)
        draw_center(draw, 1610, "看起来很严谨，其实全靠语气", F_MED, fill=ORANGE, stroke=0)
    return img


def scene_hallucinate(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "AI开始表演")
    draw_center(draw, 155, "它真的很自信", F_MED, fill=YELLOW, stroke=3)
    local = t - 13.0
    y = 250
    y = chat_bubble(
        draw,
        y,
        "AI",
        typewriter("已接入量子加密登录。\n请调用 miracle 接口完成鉴权。", local, 0.05, 40),
        False,
    )
    if local > 1.4:
        y = chat_bubble(draw, y, "我", typewriter("这个接口是你刚编的吧？", local, 1.4, 28), True)
    if local > 2.2:
        y = chat_bubble(
            draw,
            y,
            "AI",
            typewriter("抱歉，刚才那是示意写法。\n真正能用的是 final 接口。", local, 2.2, 40),
            False,
        )
    if local > 3.4:
        rounded_rect(draw, (80, 1480, 1000, 1680), 28, (48, 22, 22), outline=RED, width=3)
        draw_center(draw, 1540, "专业感拉满，接口是现编的", F_MED, fill=RED, stroke=0)
    return img


def scene_beg(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "提示词玄学")
    draw_center(draw, 155, "开始加码", F_MED, fill=YELLOW, stroke=3)
    local = t - 18.0
    lines_src = [
        (0.05, "请务必认真。"),
        (0.55, "请一定认真。"),
        (1.05, "请千万认真。"),
        (1.55, "求求你认真一点。"),
        (2.2, "这次要是再编接口，我真的会谢。"),
    ]
    y = 260
    for start, text in lines_src:
        shown = typewriter(text, local, start, 26)
        if shown:
            y = chat_bubble(draw, y, "我", shown, True)
    if local > 3.2:
        rounded_rect(draw, (80, 1560, 1000, 1740), 28, CARD, outline=ORANGE, width=3)
        draw_center(draw, 1610, "提示词写到最后，像在求神", F_MED, fill=ORANGE, stroke=0)
    return img


def scene_boss(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "上线前一分钟")
    local = t - 23.0
    draw_center(draw, 170, "老板来问进度", F_MED, fill=YELLOW, stroke=3)
    y = 280
    y = chat_bubble(draw, y, "老板", typewriter("这个今天能上吗？", local, 0.05, 20), False)
    if local > 0.9:
        y = chat_bubble(draw, y, "我", typewriter("能。AI说可以了。", local, 0.9, 20), True)
    if local > 1.8:
        rounded_rect(draw, (56, 820, 1024, 1240), 28, CARD)
        draw.text((88, 850), "其实屏幕上是：", font=F_SMALL, fill=MUTED)
        msg = typewriter("作为AI，我无法保证这段代码\n能在生产环境运行。", local, 1.9, 28)
        draw_wrapped_center(draw, 940, msg, F_BODY, 860, fill=WHITE, stroke=0, gap=10)
    if local > 3.2:
        chat_bubble(draw, 1300, "我", "先上。出了问题再让AI修。", True)
        draw_center(draw, 1680, "上线靠提示词，修bug也靠提示词", F_SMALL, fill=ORANGE, stroke=2)
    return img


def scene_punch(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "真相揭晓")
    local = t - 28.0
    draw_center(draw, 360, "这不是提示词工程", F_BIG, fill=WHITE, stroke=4)
    if local > 0.6:
        draw_center(draw, 480, "这是草台班子现场", F_TITLE, fill=YELLOW, stroke=6)
    if local > 1.5:
        items = [
            "需求靠猜",
            "接口靠编",
            "上线靠赌",
            "复盘靠再写一句提示词",
        ]
        y = 700
        for i, item in enumerate(items):
            if local > 1.5 + i * 0.45:
                rounded_rect(draw, (140, y, 940, y + 110), 24, CARD2)
                draw_center(draw, y + 28, item, F_MED, fill=WHITE, stroke=0)
                y += 130
    return img


def scene_end(t: float) -> Image.Image:
    img, draw = new_canvas()
    draw_header(draw, "评论区开工")
    draw_center(draw, 420, "你写过最离谱的", F_BIG, fill=WHITE, stroke=4)
    draw_center(draw, 520, "提示词是什么？", F_TITLE, fill=YELLOW, stroke=6)
    rounded_rect(draw, (90, 760, 990, 1180), 32, CARD, outline=YELLOW, width=3)
    draw_wrapped_center(
        draw,
        830,
        "我先来：\n请你扮演一个不会胡说的AI\n然后它回我：好的，我保证",
        F_MED,
        820,
        fill=WHITE,
        stroke=0,
        gap=20,
    )
    draw_center(draw, 1360, "关注我，看更多提示词翻车", F_MED, fill=ORANGE, stroke=3)
    draw_center(draw, 1480, "评论区交出你的神级提示词", F_SMALL, fill=MUTED, stroke=0)
    return img


SCENES = [
    (0.0, 3.2, scene_hook),
    (3.2, 8.0, scene_simple),
    (8.0, 13.0, scene_inflate),
    (13.0, 18.0, scene_hallucinate),
    (18.0, 23.0, scene_beg),
    (23.0, 28.0, scene_boss),
    (28.0, 33.5, scene_punch),
    (33.5, 38.0, scene_end),
]


def render_frame(t: float) -> Image.Image:
    for start, end, fn in SCENES:
        if start <= t < end or (t >= DURATION - 1e-6 and end == DURATION):
            img = fn(t)
            # quick flash cut
            if 0 < (t - start) < 0.08 and start > 0:
                overlay = Image.new("RGB", (W, H), YELLOW)
                img = Image.blend(img, overlay, 0.35)
            return img
    return scene_end(t)


def write_bgm(path: Path, duration: float = DURATION, sr: int = 44100) -> None:
    n = int(duration * sr)
    bpm = 118
    beat = 60.0 / bpm
    samples = [0.0] * n

    def add_tone(start: float, length: float, freq: float, amp: float, kind: str = "sine") -> None:
        s0 = int(start * sr)
        ln = int(length * sr)
        for i in range(ln):
            idx = s0 + i
            if idx >= n:
                break
            env = 1.0
            attack = int(0.01 * sr)
            release = int(0.08 * sr)
            if i < attack:
                env = i / max(1, attack)
            if i > ln - release:
                env *= max(0.0, (ln - i) / max(1, release))
            tt = i / sr
            if kind == "square":
                v = 1.0 if math.sin(2 * math.pi * freq * tt) >= 0 else -1.0
            elif kind == "noise":
                # cheap deterministic noise
                v = ((idx * 1103515245 + 12345) & 0x7FFFFFFF) / 0x7FFFFFFF * 2 - 1
            else:
                v = math.sin(2 * math.pi * freq * tt)
            samples[idx] += amp * env * v

    t = 0.0
    step = 0
    while t < duration:
        # kick
        add_tone(t, 0.12, 70, 0.55, "sine")
        add_tone(t, 0.04, 0, 0.18, "noise")
        # hat
        add_tone(t + beat / 2, 0.04, 0, 0.08, "noise")
        # snare on 2 and 4
        if step % 2 == 1:
            add_tone(t, 0.08, 180, 0.18, "noise")
        # bass
        bass_freq = [82.4, 82.4, 98.0, 73.4][step % 4]
        add_tone(t, beat * 0.9, bass_freq, 0.16, "square")
        # comedy stab on scene cuts
        t += beat
        step += 1

    for cut in (3.2, 8.0, 13.0, 18.0, 23.0, 28.0, 33.5):
        add_tone(cut, 0.18, 523.25, 0.12, "sine")
        add_tone(cut, 0.18, 659.25, 0.08, "sine")

    # normalize
    peak = max(1e-6, max(abs(x) for x in samples))
    scale = 0.85 / peak
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for x in samples:
            v = int(max(-1.0, min(1.0, x * scale)) * 32767)
            frames += struct.pack("<h", v)
        wf.writeframes(frames)


def encode(video_path: Path, bgm_path: Path, silent_path: Path) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(bgm_path),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(video_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    total = int(DURATION * FPS)
    preview_times = {2.6, 7.2, 11.5, 17.4, 21.5, 26.8, 31.5, 36.5}
    preview_dir = OUT_DIR / "previews"
    preview_dir.mkdir(parents=True, exist_ok=True)
    try:
        for i in range(total):
            t = i / FPS
            frame = render_frame(t)
            proc.stdin.write(frame.tobytes())
            for pt in list(preview_times):
                if abs(t - pt) < 1 / FPS:
                    frame.save(preview_dir / f"t{pt:.1f}.png")
                    preview_times.remove(pt)
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        code = proc.wait()
        if code != 0:
            raise RuntimeError(f"ffmpeg failed ({code}): {stderr[-2000:]}")
    finally:
        if proc.poll() is None:
            proc.kill()

    silent_cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-c:v",
        "copy",
        "-an",
        str(silent_path),
    ]
    subprocess.check_call(silent_cmd)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bgm = OUT_DIR / "original_bgm.wav"
    video = OUT_DIR / "prompt_caotaibanzi_douyin.mp4"
    silent = OUT_DIR / "prompt_caotaibanzi_douyin_silent.mp4"
    cover = OUT_DIR / "cover.png"
    print("writing original bgm...")
    write_bgm(bgm)
    print("rendering frames and encoding...")
    encode(video, bgm, silent)
    render_frame(1.8).save(cover)
    print(f"wrote {video}")
    print(f"wrote {silent}")
    print(f"wrote {cover}")


if __name__ == "__main__":
    main()
