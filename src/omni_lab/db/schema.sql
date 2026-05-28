CREATE TABLE IF NOT EXISTS market_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    ticker TEXT NOT NULL,
    price REAL,
    volume REAL,
    observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS derivative_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    ticker TEXT NOT NULL,
    open_interest REAL,
    open_interest_change REAL,
    funding REAL,
    predicted_funding REAL,
    long_short_ratio REAL,
    long_liquidations REAL,
    short_liquidations REAL,
    observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    ticker TEXT,
    alert_type TEXT NOT NULL,
    severity INTEGER NOT NULL DEFAULT 1 CHECK (severity BETWEEN 0 AND 5),
    message TEXT NOT NULL,
    raw_payload TEXT,
    observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT,
    keywords TEXT,
    importance INTEGER NOT NULL DEFAULT 1 CHECK (importance BETWEEN 0 AND 5),
    url TEXT,
    observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS social_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    author TEXT,
    ticker TEXT,
    keywords TEXT,
    attention_score INTEGER NOT NULL DEFAULT 0 CHECK (attention_score BETWEEN -5 AND 5),
    crowd_state TEXT,
    raw_text TEXT,
    observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trade_ideas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    direction TEXT NOT NULL,
    setup_type TEXT NOT NULL,
    entry_zone TEXT,
    stop TEXT,
    take_profits TEXT,
    invalidation TEXT NOT NULL,
    wrong_if TEXT NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS decision_journal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pavel_thought TEXT NOT NULL,
    screenshot_path TEXT,
    emotional_state TEXT,
    risk_state TEXT,
    asset TEXT,
    outcome TEXT,
    mistake TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS omni_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset TEXT NOT NULL,
    macro_score INTEGER NOT NULL DEFAULT 0 CHECK (macro_score BETWEEN -5 AND 5),
    btc_risk_score INTEGER NOT NULL DEFAULT 0 CHECK (btc_risk_score BETWEEN -5 AND 5),
    derivatives_score INTEGER NOT NULL DEFAULT 0 CHECK (derivatives_score BETWEEN -5 AND 5),
    flow_score INTEGER NOT NULL DEFAULT 0 CHECK (flow_score BETWEEN -5 AND 5),
    technical_score INTEGER NOT NULL DEFAULT 0 CHECK (technical_score BETWEEN -5 AND 5),
    news_score INTEGER NOT NULL DEFAULT 0 CHECK (news_score BETWEEN -5 AND 5),
    retail_attention_score INTEGER NOT NULL DEFAULT 0 CHECK (retail_attention_score BETWEEN -5 AND 5),
    trader_state_score INTEGER NOT NULL DEFAULT 0 CHECK (trader_state_score BETWEEN -5 AND 5),
    scenario TEXT,
    confirmations TEXT,
    risks TEXT,
    invalidation TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS risk_checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset TEXT NOT NULL,
    account_equity REAL,
    entry_price REAL,
    stop_price REAL,
    liquidation_price REAL,
    leverage REAL,
    position_size REAL,
    risk_usdt REAL,
    total_portfolio_risk_usdt REAL,
    correlation_risk TEXT,
    new_positions_allowed INTEGER NOT NULL DEFAULT 1,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

