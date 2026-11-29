#!/usr/bin/env python3
"""Assemble the defense screencast: intro card + LIVE run + outro card + RU voiceover.

Input : out/live/live_run.mp4 (live terminal recording of a real agent run)
Output: out/live/screencast.mp4  (HQ)  and  out/live/screencast_lossless.mp4

Cards are rendered with PIL; narration with edge-tts (ru-RU-DmitryNeural, +8%);
true TTS durations are measured by PCM decode; everything is stitched with ffmpeg.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIVE = ROOT / "out" / "live"
W, H = 1920, 1080
ACCENT = (229, 139, 109)
BG = (15, 27, 45)
FG = (232, 238, 247)
MUTED = (159, 176, 199)

INTRO = ("OpenSpec Archaeologist — агентская крю на LangGraph, которая восстанавливает "
         "OpenSpec-спецификации из brownfield-репозитория. Сейчас — живой прогон: даём "
         "репозиторий без спецификаций и смотрим, как крю Explorer, Analyst, SpecAuthor, "
         "Validator и Curator проходит цикл: вызывает инструменты и RAG, общается по "
         "протоколу A2A и пишет отчёт.")
OUTRO = ("Итог: восстановленный каталог openspec, отчёт с метриками и полный детальный лог. "
         "Проверки зелёные: тесты, openspec validate и fact-check продукта против учебных "
         "ноутбуков. Код, презентация и скринкаст — в репозитории.")


def _font(size: int, bold: bool = False):
    base = "/usr/share/fonts/truetype/dejavu/"
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(base + name, size)


def _wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def card(path: pathlib.Path, title: str, body: str) -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    tf, bf = _font(72, True), _font(34)
    d.text((120, 300), title, font=tf, fill=FG)
    d.rectangle([120, 410, 120 + 260, 418], fill=ACCENT)
    y = 470
    for ln in _wrap(d, body, bf, W - 260):
        d.text((120, y), ln, font=bf, fill=MUTED)
        y += 52
    d.text((120, H - 90), "OpenSpec Archaeologist · SberUniversity", font=_font(26), fill=MUTED)
    img.save(path)


def sh(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def tts(text: str, out_mp3: pathlib.Path) -> None:
    """edge-tts with retries + space-before-comma normalization + per-sentence fallback."""
    import time
    text = re.sub(r"\s+,", ",", text).strip()

    def _edge(t: str, path: pathlib.Path) -> None:
        sh(["edge-tts", "--voice", "ru-RU-DmitryNeural", "--rate", "+8%",
            "--text", t, "--write-media", str(path)])

    for attempt in range(1, 7):
        try:
            _edge(text, out_mp3)
            if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                return
        except subprocess.CalledProcessError:
            pass
        time.sleep(2 + 2 * attempt)

    # fallback: synthesize per sentence, then concat (speech-only, re-encode)
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    pieces = []
    for i, part in enumerate(parts):
        piece = out_mp3.with_suffix(f".{i}.mp3")
        for attempt in range(1, 7):
            try:
                _edge(part, piece)
                if piece.exists() and piece.stat().st_size > 1000:
                    pieces.append(piece)
                    break
            except subprocess.CalledProcessError:
                pass
            time.sleep(2)
        else:
            raise RuntimeError(f"edge-tts sentence failed: {part[:40]!r}")
    inputs = sum([["-i", str(p)] for p in pieces], [])
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", f"concat=n={len(pieces)}:v=0:a=1[a]", "-map", "[a]", str(out_mp3)] + 
       (["-c:a", "libmp3lame"] if out_mp3.suffix == ".mp3" else []))


def true_dur(mp3: pathlib.Path) -> float:
    out = subprocess.run(["ffmpeg", "-i", str(mp3), "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
                         check=True, capture_output=True).stdout
    return len(out) / 2 / 24000


def video_dur(p: pathlib.Path) -> float:
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                 "-show_entries", "format=duration", "-of", "csv=p=0", str(p)])
    return float(o.decode().strip())


def main() -> int:
    LIVE.mkdir(parents=True, exist_ok=True)
    live = LIVE / "live_run.mp4"
    live_len = video_dur(live)

    card(LIVE / "intro.png", "OpenSpec Archaeologist", INTRO)
    card(LIVE / "outro.png", "Результат", OUTRO)
    have_tts = True
    try:
        tts(INTRO, LIVE / "intro.mp3")
        tts(OUTRO, LIVE / "outro.mp3")
        intro_len = true_dur(LIVE / "intro.mp3") + 1.5
        outro_len = true_dur(LIVE / "outro.mp3") + 2.5
    except Exception as exc:  # noqa: BLE001 - narration is optional; still ship the live video
        print("TTS недоступен (rate-limit?) — собираю без озвучки:", exc)
        have_tts = False
        intro_len, outro_len = 8.0, 6.0

    # silent video segments from the cards
    for name, dur in [("intro", intro_len), ("outro", outro_len)]:
        sh(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(LIVE / f"{name}.png"),
            "-t", f"{dur:.3f}", "-r", "30", "-vf", "scale=1920:1080,setsar=1",
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(LIVE / f"{name}.mp4")])

    # concat video (normalize fps/scale/sar)
    fc = ("[0:v]fps=30,scale=1920:1080,setsar=1[v0];"
          "[1:v]fps=30,scale=1920:1080,setsar=1[v1];"
          "[2:v]fps=30,scale=1920:1080,setsar=1[v2];"
          "[v0][v1][v2]concat=n=3:v=1:a=0[v]")
    sh(["ffmpeg", "-y", "-loglevel", "error",
        "-i", str(LIVE / "intro.mp4"), "-i", str(live), "-i", str(LIVE / "outro.mp4"),
        "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "20",
        "-pix_fmt", "yuv420p", str(LIVE / "video.mp4")])

    # narration track: intro speech + silence(live) + outro speech (or full silence)
    if have_tts:
        fc_a = (f"[0:a]aformat=sample_rates=24000:channel_layouts=mono,apad,atrim=0:{intro_len:.3f}[i];"
                f"aevalsrc=0:d={live_len:.3f}:s=24000:c=mono[si];"
                f"[1:a]aformat=sample_rates=24000:channel_layouts=mono,apad,atrim=0:{outro_len:.3f}[o];"
                f"[i][si][o]concat=n=3:v=0:a=1[a]")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(LIVE / "intro.mp3"),
            "-i", str(LIVE / "outro.mp3"), "-filter_complex", fc_a, "-map", "[a]",
            str(LIVE / "narration.wav")])
    else:
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
            "-i", f"anullsrc=r=24000:cl=mono", "-t", f"{intro_len + live_len + outro_len:.3f}",
            str(LIVE / "narration.wav")])

    total = intro_len + live_len + outro_len
    for tag, crf in [("screencast.mp4", "23"), ("screencast_lossless.mp4", "0")]:
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(LIVE / "video.mp4"),
            "-i", str(LIVE / "narration.wav"), "-t", f"{total:.3f}",
            "-c:v", "libx264", "-crf", crf, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", str(LIVE / tag)])
    print(f"intro={intro_len:.1f}s live={live_len:.1f}s outro={outro_len:.1f}s total={total:.1f}s")
    print("OUT:", LIVE / "screencast.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
