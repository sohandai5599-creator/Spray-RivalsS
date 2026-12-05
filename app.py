#!/usr/bin/env python3
"""
VoidGate — serve one Lua payload only to allowlisted IPs / executor-like clients.
Run on YOUR VPS. Put your public IP in config.json allowed_ips.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from flask import Flask, Request, Response, abort, request

ROOT = Path(__file__).resolve().parent
CFG_PATH = ROOT / "config.json"


def load_cfg() -> dict:
    with open(CFG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def client_ip(req: Request) -> str:
    # Prefer direct peer; only trust X-Forwarded-For if you terminate TLS on a proxy you control
    xff = req.headers.get("X-Forwarded-For", "")
    if xff and os.environ.get("VOIDGATE_TRUST_PROXY") == "1":
        return xff.split(",")[0].strip()
    return (req.remote_addr or "").strip()


def ua_allowed(ua: str, keywords: list[str]) -> bool:
    if not ua:
        return False
    u = ua.lower()
    for kw in keywords:
        if kw.lower() in u:
            return True
    # many executors send empty or minimal UA — optional strict mode off by default
    return False


def is_allowed(req: Request, cfg: dict) -> bool:
    ip = client_ip(req)
    allowed = set(cfg.get("allowed_ips") or [])
    if ip in allowed:
        return True
    # CIDR-less exact match only; also allow private LAN if configured
    if cfg.get("allow_executor_ua", True):
        ua = req.headers.get("User-Agent", "")
        if ua_allowed(ua, cfg.get("executor_ua_keywords") or []):
            return True
        # loadstring/HttpGet from some executors: no UA but has Roblox-related headers is rare
        # Optional: shared secret header so only your loader works
        secret = cfg.get("shared_secret") or os.environ.get("VOIDGATE_SECRET")
        if secret and req.headers.get("X-Void-Key") == secret:
            return True
    return False


app = Flask(__name__)


@app.after_request
def no_cache(resp: Response):
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@app.route("/", methods=["GET", "HEAD"])
@app.route("/script", methods=["GET", "HEAD"])
@app.route("/raw", methods=["GET", "HEAD"])
def script():
    cfg = load_cfg()
    reject = cfg.get("reject_message") or "fuck off skids Angle daddy on top"

    if not is_allowed(request, cfg):
        # plain text reject — not the script
        return Response(reject + "\n", status=403, mimetype="text/plain; charset=utf-8")

    path = ROOT / cfg.get("script_path", "data/script.lua")
    if not path.is_file():
        return Response("script missing on server\n", status=500, mimetype="text/plain")

    data = path.read_text(encoding="utf-8", errors="replace")
    return Response(data, status=200, mimetype="text/plain; charset=utf-8")


@app.route("/health", methods=["GET"])
def health():
    # closed health — same gate
    cfg = load_cfg()
    if not is_allowed(request, cfg):
        return Response(cfg.get("reject_message", "no") + "\n", status=403, mimetype="text/plain")
    return Response("ok\n", mimetype="text/plain")


def main():
    cfg = load_cfg()
    host = cfg.get("bind_host", "0.0.0.0")
    port = int(cfg.get("bind_port", 8787))
    print(f"VoidGate on http://{host}:{port}")
    print("Edit config.json allowed_ips — put YOUR public IP")
    print("Optional: export VOIDGATE_SECRET=... and send header X-Void-Key")
    app.run(host=host, port=port, threaded=True)


if __name__ == "__main__":
    main()
