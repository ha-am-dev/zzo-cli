#!/usr/bin/env python3
"""zzo-cli — tiny command line client for the ZZO link service (https://zzo.kr).

Usage:
  python zzo.py shorten https://example.com/some/long/path
  python zzo.py shorten https://example.com --alias my-link
  python zzo.py qr https://zzo.kr/Ab -o link.png
  python zzo.py stats https://zzo.kr/Ab

No API key is required for the public endpoints. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://zzo.kr"
UA = "zzo-cli/1.0 (+https://zzo.kr)"


def _post(url: str, payload: dict) -> dict:
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": UA, "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())


def _get(url: str) -> bytes | dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
        ctype = resp.headers.get("Content-Type", "")
        if "json" in ctype:
            return json.loads(data.decode())
        return data


def shorten(url: str, alias: str | None = None) -> dict:
    payload = {"url": url}
    if alias:
        payload["alias"] = alias
    return _post(f"{BASE}/api/shorten", payload)


def qr(url: str, out: str, size: int = 512) -> str:
    query = urllib.parse.urlencode({"url": url, "size": size})
    data = _get(f"{BASE}/api/qr/download?{query}")
    if isinstance(data, dict):
        raise RuntimeError(f"unexpected JSON response: {data}")
    with open(out, "wb") as fh:
        fh.write(data)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zzo", description="Shorten links with zzo.kr")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_short = sub.add_parser("shorten", help="create a short link")
    p_short.add_argument("url")
    p_short.add_argument("--alias", help="custom short code")

    p_qr = sub.add_parser("qr", help="download a QR image for a short link")
    p_qr.add_argument("url")
    p_qr.add_argument("-o", "--out", default="link-qr.png")
    p_qr.add_argument("--size", type=int, default=512)

    args = parser.parse_args(argv)

    try:
        if args.cmd == "shorten":
            result = shorten(args.url, args.alias)
            print(json.dumps(result, ensure_ascii=False))
            return 0
        if args.cmd == "qr":
            path = qr(args.url, args.out, args.size)
            print(path)
            return 0
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        print(f"HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"network error: {exc.reason}", file=sys.stderr)
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
