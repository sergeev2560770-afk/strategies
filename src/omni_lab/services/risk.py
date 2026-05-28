from pydantic import BaseModel, Field


class PositionRiskInput(BaseModel):
    account_equity: float = Field(gt=0)
    risk_percent: float = Field(gt=0, le=10)
    entry_price: float = Field(gt=0)
    stop_price: float = Field(gt=0)
    leverage: float = Field(gt=0, le=125)


class PositionRiskResult(BaseModel):
    risk_usdt: float
    stop_distance_percent: float
    position_size_units: float
    notional_usdt: float


def calculate_position_risk(data: PositionRiskInput) -> PositionRiskResult:
    risk_usdt = data.account_equity * data.risk_percent / 100
    stop_distance = abs(data.entry_price - data.stop_price)
    if stop_distance == 0:
        raise ValueError("Stop price must differ from entry price.")
    position_size_units = risk_usdt / stop_distance
    notional_usdt = position_size_units * data.entry_price
    stop_distance_percent = stop_distance / data.entry_price * 100
    return PositionRiskResult(
        risk_usdt=round(risk_usdt, 2),
        stop_distance_percent=round(stop_distance_percent, 3),
        position_size_units=round(position_size_units, 6),
        notional_usdt=round(notional_usdt, 2),
    )

