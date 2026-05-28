# Pavel OMNI Lab / STORM-360

Read-only каркас аналитического крипто-деска. Цель первого этапа: dashboard, SQLite-память, ручной ввод идей/новостей/журнала, Telegram alerts и TradingView webhook без автоторговли.

## Статус безопасности

- Автоторговля отключена: `ENABLE_AUTO_TRADING=false`.
- Seed-фразы, приватные ключи и ключи вывода средств не хранятся в проекте.
- Настоящий `.env` не коммитится.
- Биржевые ключи на будущих этапах: только read-only.
- Любая идея должна иметь `invalidation` и `wrong_if`.

## Что уже есть

- Структура папок `00_inbox` ... `17_security`.
- SQLite-схема для market data, derivatives, alerts, news, social signals, trade ideas, decision journal, OMNI scores и risk checks.
- Streamlit dashboard с вкладками Overview, BTC Risk, Derivatives, Watchlist, News, Telegram, Alerts, Trade Ideas, Risk и Journal.
- FastAPI endpoint `POST /webhooks/tradingview`.
- Telegram bot scaffold с командами `status`, `risk`, `btc`, `hype`, `news`, `positions`, `journal`, `idea`, `storm`, `omni`, `help`.
- Конфиги `13_configs/watchlist.yml`, `13_configs/news_keywords.yml`, `13_configs/strategies.yml`.

## Требования

На этой машине проверка показала:

- `git` сейчас не найден в PATH.
- `python` указывает на Windows Store stub, полноценный Python не найден.
- `py` launcher не найден.
- `winget` недоступен.

Нужно вручную установить:

1. Python 3.11+ с включенным `Add python.exe to PATH`.
2. Git for Windows.
3. VS Code.
4. Docker Desktop.
5. Telegram Desktop.
6. DB Browser for SQLite.

После установки открыть новый PowerShell и проверить:

```powershell
git --version
python --version
```

## Запуск

Из папки проекта:

```powershell
cd C:\Users\User\CodexProjects\strategies\Pavel_OMNI_Lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Создать настоящий `.env` из примера:

```powershell
Copy-Item .env.example .env
```

Запустить dashboard:

```powershell
streamlit run src\omni_lab\dashboard\app.py
```

Запустить API:

```powershell
uvicorn omni_lab.api.main:app --reload --app-dir src
```

Запустить Telegram bot:

```powershell
python -m omni_lab.bot.telegram_bot
```

## Telegram

В `.env` заполнить:

```env
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

Первый тест без бота: открыть dashboard, вкладка `Telegram`, нажать `Send test alert`.

## TradingView webhook

Endpoint:

```text
POST http://127.0.0.1:8000/webhooks/tradingview
```

Пример payload:

```json
{
  "secret": "change-me",
  "ticker": "BTCUSDT",
  "timeframe": "15m",
  "price": 100000,
  "signal_type": "level_retest",
  "indicator": "manual",
  "direction": "long",
  "confidence": 0.62,
  "message": "BTC retest alert. Confirm derivatives and risk before action.",
  "time": "2026-05-28T12:00:00Z"
}
```

PowerShell test:

```powershell
$body = @{
  secret = "change-me"
  ticker = "BTCUSDT"
  timeframe = "15m"
  price = 100000
  signal_type = "level_retest"
  indicator = "manual"
  direction = "long"
  confidence = 0.62
  message = "BTC retest alert. Confirm derivatives and risk before action."
  time = "2026-05-28T12:00:00Z"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/webhooks/tradingview -ContentType "application/json" -Body $body
```

## TradingView layout STORM CORE

Символы:

```text
BTC, ETH, SOL, HYPE, BTC dominance, USDT dominance, ETH/BTC, TOTAL2, TOTAL3,
QQQ, SPY, NVDA, DXY, US10Y, WTI, Brent, Gold, Silver
```

Таймфреймы:

```text
1m execution, 5m scalp, 15m intraday confirmation, 1h structure, 4h big picture, 1D market regime
```

Индикаторы:

```text
EMA 20/50/100/200, VWAP, Volume Profile/VPVR, RSI, Stochastic RSI, MACD,
Bollinger Bands, ATR, KDJ if available, market structure, pivot high-low,
CVD/volume delta, session volume profile, fixed range volume profile
```

## Порядок проверки

1. Dashboard открывается.
2. Вкладка Watchlist показывает группы активов.
3. Вкладка News сохраняет событие в SQLite.
4. Вкладка Trade Ideas сохраняет идею с `invalidation` и `wrong_if`.
5. Вкладка Journal сохраняет заметку.
6. Вкладка Telegram сохраняет test alert и отправляет его при заполненном `.env`.
7. FastAPI `/health` отвечает `{"ok": true, "auto_trading": false}`.
8. TradingView webhook сохраняет alert и отправляет Telegram-сообщение при заполненном `.env`.

## Roadmap

Этап 1: безопасный read-only контур.  
Этап 2: live-источники CoinGlass, Coinalyze, Hyblock, Glassnode, CryptoQuant.  
Этап 3: Telegram/X/YouTube/news scanners и AI-сводки.  
Этап 4: backtesting, расширенный risk engine и проверенные полуавтоматические сценарии.

