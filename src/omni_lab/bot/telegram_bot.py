from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from omni_lab.core.config import get_settings
from omni_lab.db.repository import init_db, insert_row


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    commands = "status risk btc hype news positions journal idea storm omni help"
    await update.message.reply_text(f"STORM commands: {commands}")


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Pavel OMNI Lab online. Mode: read-only. Auto-trading: disabled.")


async def journal_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    note = " ".join(context.args).strip()
    if not note:
        await update.message.reply_text("Use: /journal note text")
        return
    row_id = insert_row("decision_journal", {"pavel_thought": note, "risk_state": "manual", "asset": ""})
    await update.message.reply_text(f"Journal note saved: #{row_id}")


async def idea_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args).strip()
    if not text:
        await update.message.reply_text("Use: /idea BTC long setup | invalidation | wrong_if | reason")
        return
    parts = [part.strip() for part in text.split("|")]
    row_id = insert_row(
        "trade_ideas",
        {
            "ticker": parts[0].split()[0].upper() if parts and parts[0].split() else "UNKNOWN",
            "direction": "manual",
            "setup_type": "telegram_note",
            "entry_zone": "",
            "stop": "",
            "take_profits": "",
            "invalidation": parts[1] if len(parts) > 1 else "manual review required",
            "wrong_if": parts[2] if len(parts) > 2 else "manual review required",
            "reason": parts[3] if len(parts) > 3 else text,
            "status": "draft",
        },
    )
    await update.message.reply_text(f"Trade idea saved: #{row_id}")


async def placeholder_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Module is ready for manual data. Live integrations are not connected yet.")


def main() -> None:
    init_db()
    token = get_settings().telegram_bot_token
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing in .env")
    app = Application.builder().token(token).build()
    for name in ["risk", "btc", "hype", "news", "positions", "storm", "omni"]:
        app.add_handler(CommandHandler(name, placeholder_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("journal", journal_command))
    app.add_handler(CommandHandler("idea", idea_command))
    app.add_handler(CommandHandler("help", help_command))
    app.run_polling()


if __name__ == "__main__":
    main()

