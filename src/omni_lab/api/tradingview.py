from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from omni_lab.core.config import get_settings
from omni_lab.db.repository import insert_row
from omni_lab.services.telegram import send_telegram_message


router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class TradingViewPayload(BaseModel):
    secret: str = Field(default="")
    ticker: str
    timeframe: str
    price: float | None = None
    signal_type: str
    indicator: str | None = None
    direction: str | None = None
    confidence: float | None = None
    message: str
    time: str | None = None


@router.post("/tradingview")
def tradingview_webhook(payload: TradingViewPayload) -> dict[str, Any]:
    settings = get_settings()
    if settings.tradingview_webhook_secret != "change-me" and payload.secret != settings.tradingview_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    observed_at = payload.time or datetime.now(timezone.utc).isoformat()
    alert_id = insert_row(
        "alerts",
        {
            "source": "tradingview",
            "ticker": payload.ticker,
            "alert_type": payload.signal_type,
            "severity": 2,
            "message": payload.message,
            "raw_payload": payload.model_dump(),
            "observed_at": observed_at,
        },
    )
    send_telegram_message(
        f"STORM alert #{alert_id}\n{payload.ticker} {payload.timeframe}\n"
        f"{payload.signal_type} {payload.direction or ''}\n{payload.message}"
    )
    return {"ok": True, "alert_id": alert_id, "auto_trading": False}

