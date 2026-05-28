import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from omni_lab.db.repository import fetch_recent, init_db, insert_row  # noqa: E402
from omni_lab.services.risk import PositionRiskInput, calculate_position_risk  # noqa: E402
from omni_lab.services.telegram import send_telegram_message  # noqa: E402


CORE_ASSETS = ["BTC", "ETH", "SOL", "HYPE", "DXY", "US10Y", "QQQ", "SPY", "NVDA", "WTI", "GOLD", "SILVER", "BTC.D", "USDT.D", "ETH/BTC", "TOTAL2", "TOTAL3"]
WATCHLIST = {
    "Core": ["BTC", "ETH", "SOL", "HYPE", "BNB", "XRP"],
    "AI infrastructure": ["ARKM", "GRT", "PYTH", "AKT", "ATH", "FET", "TAO", "RNDR", "NEAR"],
    "Privacy": ["XMR", "ZEC", "DASH"],
    "High beta retail": ["DOGE", "PEPE", "WIF", "BONK", "PENGU", "ENA", "APT", "SUI", "SEI", "ICP", "WLD"],
    "Macro": ["QQQ", "SPY", "SPX", "NDX", "NVDA", "AMD", "INTC", "TSLA", "DXY", "US10Y", "VIX", "MOVE"],
    "Commodities": ["WTI", "Brent", "Gold", "Silver", "Copper", "Natural Gas"],
}


def table(name: str, limit: int = 25) -> None:
    rows = fetch_recent(name, limit)
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


st.set_page_config(page_title="Pavel OMNI Lab", layout="wide")
init_db()

st.title("Pavel OMNI Lab / STORM-360")
st.caption("Read-only analytics desk. Auto-trading disabled.")

tabs = st.tabs(["Overview", "BTC Risk", "Derivatives", "Watchlist", "News", "Telegram", "Alerts", "Trade Ideas", "Risk", "Journal"])

with tabs[0]:
    st.subheader("Core Market Board")
    cols = st.columns(4)
    for idx, asset in enumerate(CORE_ASSETS):
        cols[idx % 4].metric(asset, "manual/live pending", "read-only")
    st.markdown("Latest alerts")
    table("alerts", 10)

with tabs[1]:
    st.subheader("BTC Risk")
    st.write("Manual BTC regime notes until live BTC, dominance, liquidity and derivatives feeds are connected.")
    with st.form("btc_risk_note"):
        note = st.text_area("BTC risk note")
        submitted = st.form_submit_button("Save BTC risk note")
        if submitted and note:
            insert_row("decision_journal", {"pavel_thought": note, "asset": "BTC", "risk_state": "btc_risk"})
            st.success("Saved")

with tabs[2]:
    st.subheader("Derivatives")
    with st.form("derivatives_form"):
        ticker = st.text_input("Ticker", "BTC")
        open_interest = st.number_input("Open interest", value=0.0)
        funding = st.number_input("Funding", value=0.0, format="%.6f")
        long_liq = st.number_input("Long liquidations", value=0.0)
        short_liq = st.number_input("Short liquidations", value=0.0)
        if st.form_submit_button("Save derivatives snapshot"):
            insert_row("derivative_metrics", {"source": "manual", "ticker": ticker.upper(), "open_interest": open_interest, "funding": funding, "long_liquidations": long_liq, "short_liquidations": short_liq})
            st.success("Saved")
    table("derivative_metrics")

with tabs[3]:
    st.subheader("Watchlist")
    for group, symbols in WATCHLIST.items():
        st.markdown(f"**{group}**")
        st.write(", ".join(symbols))

with tabs[4]:
    st.subheader("News Scanner")
    with st.form("news_form"):
        source = st.text_input("Source", "manual")
        title = st.text_input("Title")
        body = st.text_area("Text")
        keywords = st.text_input("Keywords")
        importance = st.slider("Importance", 0, 5, 1)
        url = st.text_input("URL")
        if st.form_submit_button("Save news event"):
            insert_row("news", {"source": source, "title": title, "body": body, "keywords": keywords, "importance": importance, "url": url})
            st.success("Saved")
    table("news")

with tabs[5]:
    st.subheader("Telegram")
    message = st.text_area("Test alert message", "STORM test alert: system online, read-only mode.")
    if st.button("Send test alert"):
        ok = send_telegram_message(message)
        insert_row("alerts", {"source": "dashboard", "ticker": "SYSTEM", "alert_type": "test", "severity": 1, "message": message})
        st.success("Sent to Telegram" if ok else "Saved locally. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to .env to send.")

with tabs[6]:
    st.subheader("Alerts")
    table("alerts")

with tabs[7]:
    st.subheader("Trade Ideas")
    with st.form("idea_form"):
        ticker = st.text_input("Ticker", "BTC")
        direction = st.selectbox("Direction", ["long", "short", "neutral", "watch"])
        setup_type = st.selectbox("Setup type", ["STORM-360", "OMNI-SYNTHESIS", "HYPE Candy Long", "Pump and Dump 2", "Macro swing", "Intraday scalp", "Rotation scanner"])
        entry_zone = st.text_input("Entry zone")
        stop = st.text_input("Stop")
        take_profits = st.text_input("Take profits")
        invalidation = st.text_area("Invalidation")
        wrong_if = st.text_area("What proves we are wrong")
        reason = st.text_area("Reason")
        status = st.selectbox("Status", ["draft", "active", "invalidated", "closed"])
        if st.form_submit_button("Save trade idea"):
            insert_row("trade_ideas", {"ticker": ticker.upper(), "direction": direction, "setup_type": setup_type, "entry_zone": entry_zone, "stop": stop, "take_profits": take_profits, "invalidation": invalidation, "wrong_if": wrong_if, "reason": reason, "status": status})
            st.success("Saved")
    table("trade_ideas")

with tabs[8]:
    st.subheader("Risk Engine")
    with st.form("risk_form"):
        asset = st.text_input("Asset", "BTC")
        equity = st.number_input("Account equity USDT", value=10000.0, min_value=1.0)
        risk_pct = st.number_input("Risk percent", value=1.0, min_value=0.1, max_value=10.0)
        entry = st.number_input("Entry price", value=100000.0, min_value=0.0001)
        stop = st.number_input("Stop price", value=99000.0, min_value=0.0001)
        leverage = st.number_input("Leverage", value=1.0, min_value=1.0, max_value=125.0)
        if st.form_submit_button("Calculate and save"):
            result = calculate_position_risk(PositionRiskInput(account_equity=equity, risk_percent=risk_pct, entry_price=entry, stop_price=stop, leverage=leverage))
            insert_row("risk_checks", {"asset": asset.upper(), "account_equity": equity, "entry_price": entry, "stop_price": stop, "leverage": leverage, "position_size": result.position_size_units, "risk_usdt": result.risk_usdt, "notes": result.model_dump_json()})
            st.json(result.model_dump())
    table("risk_checks")

with tabs[9]:
    st.subheader("Decision Journal")
    with st.form("journal_form"):
        thought = st.text_area("Pavel thought / decision context")
        screenshot = st.text_input("Screenshot path")
        emotion = st.text_input("Emotional state")
        risk_state = st.text_input("Risk state")
        asset = st.text_input("Asset")
        outcome = st.text_area("Outcome")
        mistake = st.text_area("Mistake")
        if st.form_submit_button("Save journal note"):
            insert_row("decision_journal", {"pavel_thought": thought, "screenshot_path": screenshot, "emotional_state": emotion, "risk_state": risk_state, "asset": asset.upper(), "outcome": outcome, "mistake": mistake})
            st.success("Saved")
    table("decision_journal")

