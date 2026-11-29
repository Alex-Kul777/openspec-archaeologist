#!/usr/bin/env python3
"""Record a LIVE run of the CLI into a video (screencast evidence).

Runs the real ``openspec-archaeologist`` CLI as a subprocess, streams its live
stdout into a self-contained terminal-styled page, and records the screen with
Playwright (chromium). Output: WebM video + the captured stdout log.

Run with a python that has Playwright (system python3 here); the child CLI uses
the project venv python so it has the package:

    /usr/bin/python3 notebooks/record_live_terminal.py \
        --repo examples/demo_live --out /tmp/oa-live-out --report /tmp/oa-live.json \
        --html docs/presentation/screencast/live_terminal.html --video-dir out/live
"""
from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--python", default=sys.executable, help="python for the child CLI (use the venv)")
    ap.add_argument("--module", default="openspec_archaeologist.cli")
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    a = ap.parse_args()

    video_dir = pathlib.Path(a.video_dir).resolve()
    video_dir.mkdir(parents=True, exist_ok=True)
    logs: list[str] = []
    t0 = time.time()

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        ctx = browser.new_context(
            viewport={"width": a.width, "height": a.height},
            record_video_dir=str(video_dir),
            record_video_size={"width": a.width, "height": a.height},
            device_scale_factor=1,
        )
        page = ctx.new_page()
        page.goto(pathlib.Path(a.html).resolve().as_uri())
        page.wait_for_function("window.ready===true", timeout=15000)

        proc = subprocess.Popen(
            [a.python, "-m", a.module, a.repo, "--out", a.out, "--report", a.report, "--no-color"],
            cwd=a.cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1, env=dict(os.environ),
        )
        assert proc.stdout is not None
        for raw in proc.stdout:
            line = raw.rstrip("\n")
            logs.append(line)
            page.evaluate("l => window.push(l)", line)
        proc.wait()
        page.evaluate("l => window.push(l)", f"[запись завершена: exit={proc.returncode}, {time.time()-t0:.0f}s]")
        time.sleep(2.5)
        video = page.video.path()
        ctx.close()
        browser.close()

    (video_dir / "stdout.log").write_text("\n".join(logs), encoding="utf-8")
    print("VIDEO:", video)
    print("LOG:", video_dir / "stdout.log")
    print("EXIT:", proc.returncode, "| dur:", round(time.time() - t0, 1), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
