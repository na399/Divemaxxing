#!/usr/bin/env python3
"""Verify the built Duckmaxxing preview renders the key submission panels."""
from __future__ import annotations

import argparse
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


KEY_TEXT = [
    "Duckmaxxing",
    "Duck Migration Map",
    "Selected Release",
    "Semantic Passport",
    "Semantic Migration Radar",
    "Semantic customs interview",
    "Wildest Migration Postcards",
    "Under the Feathers of Duckmaxxing",
]


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for_server(url: str, timeout_seconds: float = 15.0) -> None:
    deadline = time.time() + timeout_seconds
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as response:
                if response.status < 500:
                    return
        except Exception as exc:  # pragma: no cover - timing dependent
            last_error = exc
        time.sleep(0.25)
    raise RuntimeError(f"Preview server did not respond at {url}: {last_error}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="../temp/duckmaxxing-submission")
    parser.add_argument("--stamp", default="")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    output_dir = (root / args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = args.stamp or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    screenshot_path = output_dir / f"duckmaxxing-rendered-preview-{stamp}.png"
    port = free_port()
    url = f"http://127.0.0.1:{port}"

    proc = subprocess.Popen(
        [
            "pnpm",
            "--dir",
            ".dive-preview",
            "exec",
            "vite",
            "preview",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        wait_for_server(url)
        try:
            from playwright.sync_api import expect, sync_playwright
        except ImportError as exc:
            raise RuntimeError("Install Playwright for rendered preview verification.") from exc

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
            page.goto(url, wait_until="networkidle")
            for text in KEY_TEXT:
                expect(page.get_by_text(text, exact=False).first).to_be_visible(timeout=10_000)
            security_button = page.get_by_role("button", name="Security feathers")
            expect(security_button).to_be_visible(timeout=10_000)
            security_button.click()
            expect(page.get_by_text("Security feathers", exact=True).first).to_be_visible(timeout=10_000)
            expect(page.get_by_text("No keyword routing, no custom fallback", exact=False).first).to_be_visible(timeout=10_000)
            page.screenshot(path=str(screenshot_path), full_page=True)
            browser.close()
        print(f"Rendered preview panels verified at {url}")
        print(f"Rendered preview screenshot: {screenshot_path}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        stdout, stderr = proc.communicate()
        if stdout.strip():
            print("Preview server stdout:")
            print(stdout.strip())
        if stderr.strip():
            print("Preview server stderr:", file=sys.stderr)
            print(stderr.strip(), file=sys.stderr)


if __name__ == "__main__":
    main()
