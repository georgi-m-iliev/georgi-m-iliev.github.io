#!/usr/bin/env python3
"""Render the resume to PDF, optionally with private details.

    python render.py -o cv.pdf --arg phone="+359 ..."

Each --arg fills in the [[contact]] with the matching `arg` in data/resume.toml.
The build happens in a temporary folder, so the values never reach the repo.
"""

import argparse
import functools
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BROWSERS = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "chrome", "msedge", "microsoft-edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
] + [
    os.path.join(os.environ[base], app)
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")
    if base in os.environ
    for app in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def key_value(text):
    key, sep, value = text.partition("=")
    if not sep or not key.strip() or not value.strip():
        raise argparse.ArgumentTypeError(f"expected NAME=VALUE, got {text!r}")
    return key.strip().lower(), value.strip()


def main():
    parser = argparse.ArgumentParser(description="Render the resume to PDF.")
    parser.add_argument("-o", "--output", type=Path, default=Path("cv.pdf"), help="default: cv.pdf")
    parser.add_argument("--arg", type=key_value, action="append", default=[], metavar="NAME=VALUE",
                        help='private contact detail, e.g. phone="+359 ..."')
    parser.add_argument("--browser", help="path to Chrome, Edge or Chromium, if it is not found")
    options = parser.parse_args()

    hugo = shutil.which("hugo")
    if not hugo:
        sys.exit("Hugo was not found. Install it from https://gohugo.io/installation/")
    browser = next(filter(None, map(shutil.which, [options.browser] if options.browser else BROWSERS)), None)
    if not browser:
        sys.exit("Chrome, Edge or Chromium was not found. Pass its path with --browser.")

    output = options.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    # The browser can hold on to its profile for a moment after it exits (Windows).
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        site = tmp / "site"
        site.mkdir()
        handler = functools.partial(QuietHandler, directory=str(site))
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            private = tmp / "private.json"
            private.write_text(json.dumps({"params": {"args": dict(options.arg)}}), encoding="utf-8")
            build = subprocess.run([
                hugo, "--source", str(ROOT), "--destination", str(site),
                "--config", f"{ROOT / 'hugo.toml'},{private}", "--baseURL", url,
            ], capture_output=True, text=True, encoding="utf-8")
            if build.returncode:
                sys.exit(f"Hugo could not build the resume.\n{build.stderr}")

            threading.Thread(target=server.serve_forever, daemon=True).start()
            pdf = tmp / "resume.pdf"
            printed = subprocess.run([
                browser, "--headless", "--disable-gpu", "--no-first-run",
                f"--user-data-dir={tmp / 'profile'}", "--virtual-time-budget=5000",
                "--no-pdf-header-footer", f"--print-to-pdf={pdf}", url,
            ], capture_output=True, text=True)
            server.shutdown()
            if not pdf.exists():
                sys.exit(f"The browser could not create the PDF.\n{printed.stderr}")
            shutil.move(pdf, output)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
