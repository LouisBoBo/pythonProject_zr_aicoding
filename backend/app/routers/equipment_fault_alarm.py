"""设备故障代码采集模拟：在「设备管理 → 设备故障」手动构造故障事件并调用本机 Webhook。

仅用于本机联调。入站 token 由本机 equipment-failure 入站服务的管理接口下发，不返回浏览器。
该能力已并入 pythonProject_dingtai（与 AI 诊断同进程、同端口）。
Webhook 地址可用 DEVICE_ALARM_WEBHOOK_URL 覆盖（默认 http://127.0.0.1:8000/hooks/mes/alarms）。
"""

from __future__ import annotations

import os
import secrets
from datetime import datetime
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/equipment-fault-alarms", tags=["设备故障采集"])

DEFAULT_WEBHOOK = "http://127.0.0.1:8000/hooks/mes/alarms"
INGEST_SUFFIX = "/hooks/mes/alarms"
# 本仓库独立服务标识；保留旧插件标识以兼容历史部署。
SERVICE_NAMES = {"equipment-failure-service", "dsh-device-alarm"}
VALID_SEVERITIES = {"critical", "high", "medium", "low"}


def _webhook_url() -> str:
    return (os.environ.get("DEVICE_ALARM_WEBHOOK_URL") or DEFAULT_WEBHOOK).strip()


def _base_url(webhook: str) -> str:
    if webhook.endswith(INGEST_SUFFIX):
        return webhook[: -len(INGEST_SUFFIX)].rstrip("/")
    return webhook.rstrip("/")


async def _ingest_token(base: str) -> str:
    """优先用显式环境变量，否则向本机入站服务的管理接口取 token。"""
    explicit = (os.environ.get("DEVICE_ALARM_INGEST_TOKEN") or "").strip()
    if explicit:
        return explicit
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            res = await client.get(f"{base}/api/alarms/ingest-token")
        if res.status_code == 200:
            data = res.json()
            if isinstance(data, dict):
                return str(data.get("token") or "").strip()
    except (httpx.HTTPError, ValueError):
        pass
    return ""


def _new_event_id() -> str:
    return f"SIM-{datetime.now().strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(3)}"


class FaultSimulateRequest(BaseModel):
    equipment_code: str = Field(..., min_length=1, description="设备编号")
    fault_code: str = Field(..., min_length=1, description="故障码")
    equipment_name: str = ""
    severity: str = "high"
    occurred_at: str | None = None
    line_code: str = ""
    station_code: str = ""
    message: str = ""
    event_id: str | None = None
    raw: dict[str, Any] | None = None


def _build_payload(req: FaultSimulateRequest) -> dict[str, Any]:
    severity = (req.severity or "medium").strip().lower()
    if severity not in VALID_SEVERITIES:
        raise HTTPException(
            status_code=400,
            detail=f"severity 须为 {'/'.join(sorted(VALID_SEVERITIES))} 之一",
        )
    occurred_at = (req.occurred_at or "").strip() or datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    return {
        "event_id": (req.event_id or "").strip() or _new_event_id(),
        "equipment_code": req.equipment_code.strip(),
        "equipment_name": (req.equipment_name or "").strip(),
        "fault_code": req.fault_code.strip(),
        "severity": severity,
        "occurred_at": occurred_at,
        "message": (req.message or "").strip(),
        "line_code": (req.line_code or "").strip(),
        "station_code": (req.station_code or "").strip(),
        "raw": req.raw or {"source": "zr_aicoding-manual-simulate"},
    }


async def _post_webhook(url: str, token: str, payload: dict[str, Any]) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            res = await client.post(url, headers=headers, json=payload)
    except httpx.HTTPError as exc:
        return {
            "ok": False,
            "error": "connect_failed",
            "detail": (
                f"连不上 Webhook {url}：{exc}。请确认设备故障入站服务已启动"
                "（pythonProject_dingtai，ALARM_INGEST_ENABLED=1，默认 127.0.0.1:8000）。"
            ),
        }
    try:
        data: Any = res.json()
    except ValueError:
        data = {"raw": res.text[:500]}
    ok = res.status_code == 200 and isinstance(data, dict) and bool(data.get("ok"))
    return {"ok": ok, "upstream_status": res.status_code, "upstream": data}


@router.post("/simulate", summary="手动模拟一次设备故障采集并调用 Webhook")
async def simulate_fault(
    payload: FaultSimulateRequest,
    _current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    built = _build_payload(payload)
    url = _webhook_url()
    token = await _ingest_token(_base_url(url))
    if not token:
        raise HTTPException(
            status_code=503,
            detail=(
                "未获取到设备故障入站 token：请先启动入站服务（pythonProject_dingtai，"
                "默认 127.0.0.1:8000），或通过 DEVICE_ALARM_INGEST_TOKEN 指定。"
            ),
        )
    result = await _post_webhook(url, token, built)
    return {"webhook": url, "request": built, **result}


@router.get("/status", summary="设备故障入站健康与最近事件")
async def fault_alarm_status(
    _current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    url = _webhook_url()
    base = _base_url(url)
    reachable = False
    detail = ""
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            health = await client.get(f"{base}{INGEST_SUFFIX}/health")
        data = health.json() if health.content else {}
        reachable = (
            health.status_code == 200
            and isinstance(data, dict)
            and data.get("service") in SERVICE_NAMES
        )
        if not reachable:
            detail = f"健康接口返回 HTTP {health.status_code}"
    except (httpx.HTTPError, ValueError) as exc:
        detail = f"连不上 {base}：{exc}。请确认设备故障入站服务已启动。"

    events: list[dict[str, Any]] = []
    token = await _ingest_token(base)
    if reachable:
        headers = {}
        if token:
            headers["X-Alarm-Token"] = token
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(
                    f"{base}/api/alarms/events",
                    params={"limit": 20},
                    headers=headers,
                )
            if res.status_code == 200:
                events = (res.json() or {}).get("items") or []
        except (httpx.HTTPError, ValueError):
            events = []

    return {
        "ok": reachable,
        "webhook": url,
        "reachable": reachable,
        "detail": detail,
        "token_configured": bool(token),
        "events": events,
    }
