from fastapi import FastAPI

from omni_lab.api.tradingview import router as tradingview_router
from omni_lab.db.repository import init_db


app = FastAPI(title="Pavel OMNI Lab API", version="0.1.0")
app.include_router(tradingview_router)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, bool | str]:
    return {"ok": True, "auto_trading": False}

