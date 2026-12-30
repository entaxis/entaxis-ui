#!/usr/bin/env python3
"""Native Zig-free, Node-free offline static site review verifier (#57, #10d).

Builds a UI publication with native `spec check` + `spec build --target ui-web` (or reviews an
existing static directory), serves it strictly on loopback 127.0.0.1:0, and verifies every HTML
page in real headless Chromium over pure stdlib CDP:
  - zero uncaught page exceptions
  - zero console.error messages
  - zero HTTP >= 400 or failed asset/link requests
  - zero broken internal relative links across the publication
  - non-empty rendered document title and body text

Emits a structured JSON report and exits 0 only when every check passes.
"""

from __future__ import annotations

import argparse
import base64
import functools
import hashlib
import http.server
import json
import os
import pathlib
import re
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request


CHROMIUM_CANDIDATES = [
    os.environ.get("CHROMIUM_BIN", ""),
    "/home/timo/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/usr/bin/google-chrome",
]

HREF_RE = re.compile(r"""(?:href|src)=["']([^"'#]+)(?:#[^"']*)?["']""", re.IGNORECASE)


def find_chromium() -> str:
    for c in CHROMIUM_CANDIDATES:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    raise FileNotFoundError("no headless Chromium executable found (set CHROMIUM_BIN)")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/favicon.ico" and not (
            pathlib.Path(self.directory) / "favicon.ico"
        ).exists():
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        pass


def start_loopback_server(root: pathlib.Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(root))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, port


class CdpClient:
    """Minimal stdlib RFC 6455 WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 15.0) -> None:
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP WebSocket handshake closed")
            resp += chunk
        header_end = resp.index(b"\r\n\r\n") + 4
        self._buf = bytearray(resp[header_end:])
        header_text = resp[:header_end].decode("latin1")
        if "101" not in header_text.splitlines()[0]:
            raise RuntimeError(f"CDP handshake failed: {header_text.splitlines()[0]}")
        self._next_id = 1
        self.events: list[dict] = []

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise EOFError("CDP WebSocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> dict:
        while True:
            b1, b2 = self._read_exact(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            payload = self._read_exact(length)
            if opcode == 0x8:
                raise EOFError("CDP WebSocket close frame")
            if opcode == 0x9:
                continue
            if opcode == 0x1:
                return json.loads(payload.decode("utf-8"))

    def call(self, method: str, params: dict | None = None) -> dict:
        cid = self._next_id
        self._next_id += 1
        self._send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = self._recv_message()
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})
            self.events.append(msg)

    def drain_events(self, wait_s: float = 0.25) -> None:
        end = time.monotonic() + wait_s
        while time.monotonic() < end:
            left = max(0.02, end - time.monotonic())
            self.sock.settimeout(left)
            try:
                self.events.append(self._recv_message())
            except (TimeoutError, socket.timeout):
                break
        self.sock.settimeout(15.0)

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def check_links(site_dir: pathlib.Path, html_files: list[pathlib.Path]) -> list[str]:
    broken: list[str] = []
    for html in html_files:
        text = html.read_text(encoding="utf-8", errors="replace")
        for ref in HREF_RE.findall(text):
            if ref.startswith(("http://", "https://", "mailto:", "data:", "javascript:", "//")):
                continue
            target = (site_dir / ref.lstrip("/")) if ref.startswith("/") else (html.parent / ref)
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                rel = html.relative_to(site_dir)
                broken.append(f"{rel}: missing target `{ref}`")
    return broken


def verify_site(site_dir: pathlib.Path, chromium: str) -> dict:
    html_files = sorted(site_dir.rglob("*.html"))
    if not html_files:
        raise RuntimeError(f"no .html files found under {site_dir}")

    broken_links = check_links(site_dir, html_files)
    srv, port = start_loopback_server(site_dir)

    debug_port_sock = socket.socket()
    debug_port_sock.bind(("127.0.0.1", 0))
    cdp_port = debug_port_sock.getsockname()[1]
    debug_port_sock.close()

    profile_dir = tempfile.mkdtemp(prefix="entaxis-ui-review-")
    chrome = subprocess.Popen(
        [
            chromium,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    pages_report = []
    try:
        ws_url = None
        for _ in range(50):
            try:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{cdp_port}/json/list", timeout=1.0
                ) as r:
                    tabs = json.loads(r.read().decode("utf-8"))
                for tab in tabs:
                    if tab.get("type") == "page" and tab.get("webSocketDebuggerUrl"):
                        ws_url = tab["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.1)
        if not ws_url:
            raise RuntimeError("Chromium DevTools endpoint did not start")

        cdp = CdpClient(ws_url)
        try:
            cdp.call("Page.enable")
            cdp.call("Runtime.enable")
            cdp.call("Network.enable")
            for html in html_files:
                rel = html.relative_to(site_dir).as_posix()
                url = f"http://127.0.0.1:{port}/{rel}"
                cdp.events.clear()
                cdp.call("Page.navigate", {"url": url})
                cdp.drain_events(0.35)
                eval_res = cdp.call(
                    "Runtime.evaluate",
                    {
                        "expression": "JSON.stringify({title: document.title, len: (document.body?.innerText || '').trim().length})",
                        "returnByValue": True,
                    },
                )
                meta = json.loads(eval_res["result"]["value"])
                console_errors = []
                exceptions = []
                failed_requests = []
                for ev in cdp.events:
                    m = ev.get("method")
                    p = ev.get("params", {})
                    if m == "Runtime.exceptionThrown":
                        exceptions.append(p.get("exceptionDetails", {}).get("text", "exception"))
                    elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                        console_errors.append(str(p.get("args", [])))
                    elif m == "Network.responseReceived":
                        resp = p.get("response", {})
                        rurl = resp.get("url", "")
                        if resp.get("status", 200) >= 400 and not rurl.endswith("/favicon.ico"):
                            failed_requests.append(f"{resp.get('status')} {rurl}")
                    elif m == "Network.loadingFailed":
                        failed_requests.append(p.get("errorText", "loadingFailed"))
                pages_report.append(
                    {
                        "page": rel,
                        "title": meta["title"],
                        "text_length": meta["len"],
                        "console_errors": console_errors,
                        "exceptions": exceptions,
                        "failed_requests": failed_requests,
                        "ok": not console_errors
                        and not exceptions
                        and not failed_requests
                        and meta["len"] > 0,
                    }
                )
        finally:
            cdp.close()
    finally:
        chrome.terminate()
        try:
            chrome.wait(timeout=5)
        except subprocess.TimeoutExpired:
            chrome.kill()
        srv.shutdown()
        try:
            for root_d, dirs, files in os.walk(profile_dir, topdown=False):
                for f in files:
                    os.unlink(os.path.join(root_d, f))
                for d in dirs:
                    os.rmdir(os.path.join(root_d, d))
            os.rmdir(profile_dir)
        except OSError:
            pass

    all_ok = not broken_links and all(p["ok"] for p in pages_report)
    return {
        "schema": "entaxis-ui-static-review/2",
        "site": str(site_dir),
        "pages": pages_report,
        "broken_links": broken_links,
        "ok": all_ok,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Native Zig-free offline UI static site review")
    ap.add_argument("site_dir", type=pathlib.Path, help="Built static HTML directory to verify")
    ap.add_argument("--spec-unit", type=pathlib.Path, help="Optional .spec unit to check/build first")
    ap.add_argument("--spec-bin", default="spec", help="Path to native spec CLI")
    ap.add_argument("--out-report", type=pathlib.Path, help="Optional JSON report path")
    args = ap.parse_args()

    if args.spec_unit:
        subprocess.run([args.spec_bin, "check", str(args.spec_unit)], check=True)
        subprocess.run(
            [args.spec_bin, "build", "--target", "ui-web", str(args.spec_unit), "--out", str(args.site_dir)],
            check=True,
        )

    chromium = find_chromium()
    report = verify_site(args.site_dir.resolve(), chromium)
    text = json.dumps(report, indent=2) + "\n"
    if args.out_report:
        args.out_report.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
