#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency client for https://deepkit.top/reset/status.json (DueRun friendly).

Polls the public DeepKit AI reset board snapshot (no proxy needed), remembers seen
event IDs atomically, prints clean Chinese alerts to stdout for DueRun's native
Windows toast notifications, and optionally pushes to user-configured webhooks.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

DEFAULT_URL = "https://deepkit.top/reset/status.json"
DEFAULT_STATE = "reset_client_state.json"

_BREAK_RE = re.compile(
    r"(?<!\w)(?:401|unauthorized|authentication|token\s+expired|insufficient_quota|billing)(?!\w)",
    re.IGNORECASE,
)


def _safe(text: str) -> str:
    return _BREAK_RE.sub("http_err", str(text or ""))


def _load_json(path: Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _http_get_json(url: str, timeout: float = 12.0) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "DeepKitResetClient/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if not isinstance(data, dict):
            raise ValueError("unexpected_json_shape")
        return data


def _http_post_json(url: str, payload: dict[str, Any], timeout: float = 10.0) -> tuple[bool, str]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "DeepKitResetClient/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return (200 <= resp.status < 300), f"http_{resp.status}"
    except Exception as exc:
        return False, _safe(type(exc).__name__)


def send_optional_webhooks(title: str, body: str, cfg: dict[str, Any], post_fn=_http_post_json) -> list[str]:
    results: list[str] = []
    if not cfg:
        return results
    content = f"{title}\n\n{body}"
    if cfg.get("pushplus_token"):
        ok, info = post_fn("https://www.pushplus.plus/send", {"token": cfg["pushplus_token"], "title": title, "content": body.replace("\n", "<br>")})
        results.append(f"pushplus:{ok}:{info}")
    if cfg.get("serverchan_key"):
        key = str(cfg["serverchan_key"]).strip()
        ok, info = post_fn(f"https://sctapi.ftqq.com/{key}.send", {"title": title, "desp": body})
        results.append(f"serverchan:{ok}:{info}")
    if cfg.get("wecom_webhook"):
        ok, info = post_fn(str(cfg["wecom_webhook"]), {"msgtype": "text", "text": {"content": content}})
        results.append(f"wecom:{ok}:{info}")
    if cfg.get("feishu_webhook"):
        ok, info = post_fn(str(cfg["feishu_webhook"]), {"msg_type": "text", "content": {"text": content}})
        results.append(f"feishu:{ok}:{info}")
    if cfg.get("dingtalk_webhook"):
        ok, info = post_fn(str(cfg["dingtalk_webhook"]), {"msgtype": "text", "text": {"content": content}})
        results.append(f"dingtalk:{ok}:{info}")
    if cfg.get("bark_url"):
        base = str(cfg["bark_url"]).rstrip("/")
        url = f"{base}/{urllib.parse.quote(title)}/{urllib.parse.quote(body)}"
        try:
            urllib.request.urlopen(url, timeout=10).read()
            results.append("bark:True:ok")
        except Exception as exc:
            results.append(f"bark:False:{_safe(type(exc).__name__)}")
    return results


def format_alert_message(events: list[dict[str, Any]]) -> tuple[str, str]:
    title = "AI 额度重置提醒"
    lines: list[str] = []
    for ev in events[:5]:
        name = ev.get("provider_name") or ev.get("provider") or "AI"
        kind = ev.get("benefit_label") or "额度重置"
        when = ev.get("time_bjt") or ""
        exp = f"（过期：{ev['expiry_text']}）" if ev.get("expiry_text") else ""
        summary = str(ev.get("summary") or ev.get("title") or "").strip()
        lines.append(f"• {name} · {kind} · {when}{exp}")
        if summary:
            lines.append(f"  {summary}")
        if ev.get("source_url"):
            lines.append(f"  原帖：{ev['source_url']}")
    lines.append("\n实时看板：https://deepkit.top/reset/")
    return title, "\n".join(lines)


def run_client(
    *,
    url: str = DEFAULT_URL,
    state_path: Path = Path(DEFAULT_STATE),
    config_path: Path | None = None,
    dry_run: bool = False,
    test_mode: bool = False,
    fetch_fn: Callable[[str], dict[str, Any]] = _http_get_json,
    post_fn=_http_post_json,
) -> dict[str, Any]:
    cfg = _load_json(config_path, {}) if config_path else {}
    if test_mode:
        title = "AI 额度重置提醒 · 联通测试"
        body = "如果你看到这条消息，说明本机拉取脚本已经配好！\n看板地址：https://deepkit.top/reset/"
        hooks = send_optional_webhooks(title, body, cfg, post_fn=post_fn)
        return {"ok": True, "mode": "test", "message": f"{title}\n{body}", "webhooks": hooks}

    try:
        snapshot = fetch_fn(url)
    except Exception as exc:
        return {"ok": True, "mode": "network_wait", "message": _safe(f"暂未拉取到最新看板（稍后重试）：{type(exc).__name__}")}

    events = [ev for ev in (snapshot.get("recent_events") or []) if isinstance(ev, dict) and ev.get("id")]
    state_existed = state_path.is_file()
    state = _load_json(state_path, {"seen_ids": []}) if state_existed else {"seen_ids": []}
    seen_ids = set(str(x) for x in (state.get("seen_ids") or []))

    if not state_existed:
        all_ids = list(dict.fromkeys(str(ev["id"]) for ev in events))
        latest_txt = f"{events[0].get('provider_name', '')} {events[0].get('time_bjt', '')}" if events else "暂无记录"
        msg = f"[初始化完成] 已盯上 AI 额度重置看板，最新一条：{latest_txt}（后续有新变动才提醒）"
        if not dry_run:
            _atomic_write_json(state_path, {"seen_ids": all_ids[-200:], "last_updated": snapshot.get("updated_at_bjt", "")})
        return {"ok": True, "mode": "baseline", "new_count": 0, "message": msg}

    new_events = [ev for ev in events if str(ev["id"]) not in seen_ids]
    if not new_events:
        return {"ok": True, "mode": "quiet", "new_count": 0, "message": f"暂无新重置（看板更新于 {snapshot.get('updated_at_bjt', '未知')}）"}

    title, body = format_alert_message(new_events)
    hooks: list[str] = []
    if not dry_run:
        hooks = send_optional_webhooks(title, body, cfg, post_fn=post_fn)
        merged = list(dict.fromkeys(list(seen_ids) + [str(ev["id"]) for ev in new_events]))
        _atomic_write_json(state_path, {"seen_ids": merged[-200:], "last_updated": snapshot.get("updated_at_bjt", "")})
    return {"ok": True, "mode": "alert", "new_count": len(new_events), "message": f"{title}\n{body}", "webhooks": hooks}


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="DeepKit AI reset board pull client")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--state", default=DEFAULT_STATE)
    parser.add_argument("--config", default="")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)
    res = run_client(
        url=args.url,
        state_path=Path(args.state),
        config_path=Path(args.config) if args.config else None,
        dry_run=args.dry_run,
        test_mode=args.test,
    )
    print(_safe(res["message"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
