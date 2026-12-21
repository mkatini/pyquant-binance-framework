"""Telegram alert & human-in-the-loop confirmation sender for PyQuant Binance Framework."""
import os
import time
import requests
from dotenv import load_dotenv
from loguru import logger

load_dotenv()


class TelegramNotifier:
    """Sends crypto trading alerts and handles Approve/Skip button confirmations."""

    def __init__(self, token: str | None = None, chat_id: str | None = None):
        self.token = (token or os.getenv("TELEGRAM_BOT_TOKEN", "")).strip()
        self.chat_id = (chat_id or os.getenv("TELEGRAM_CHAT_ID", "")).strip()
        self.base_url = f"https://api.telegram.org/bot{self.token}"

    def is_configured(self) -> bool:
        return bool(self.token and self.chat_id)

    def send_message(self, text: str) -> bool:
        if not self.is_configured():
            logger.warning("TelegramNotifier not configured (missing token or chat_id).")
            return False
        try:
            resp = requests.post(
                f"{self.base_url}/sendMessage",
                json={"chat_id": self.chat_id, "text": text, "parse_mode": "Markdown"},
                timeout=10,
            )
            if resp.ok:
                return True
            logger.warning(f"Telegram send failed ({resp.status_code}): {resp.text}")
            return False
        except Exception as exc:
            logger.error(f"Telegram error: {exc}")
            return False

    def ask_confirmation(self, symbol: str, side: str, price: float, qty: float, stop_loss: float, timeout_sec: int = 300) -> bool:
        """Sends an Approve / Skip prompt to Telegram and waits up to timeout_sec for a tap."""
        if not self.is_configured():
            logger.warning("Telegram not configured — defaulting to SKIP for safety.")
            return False

        # Flush any old button taps so a stale click never approves a new trade
        offset = None
        try:
            r = requests.get(f"{self.base_url}/getUpdates", params={"timeout": 0}, timeout=10).json()
            if r.get("result"):
                offset = r["result"][-1]["update_id"] + 1
        except Exception:
            pass

        text = (
            f"🟡 *CONFIRM BINANCE {side.upper()} — {symbol}*\n"
            f"• *Price:* `{price:.2f}`\n"
            f"• *Qty:* `{qty:.6f}`\n"
            f"• *Stop-Loss:* `{stop_loss:.2f}`\n\n"
            f"_Tap below within {timeout_sec // 60} min to execute or skip._"
        )
        reply_markup = {
            "inline_keyboard": [
                [
                    {"text": "✅ Approve", "callback_data": "approve"},
                    {"text": "❌ Skip", "callback_data": "skip"},
                ]
            ]
        }

        try:
            sent = requests.post(
                f"{self.base_url}/sendMessage",
                json={
                    "chat_id": self.chat_id,
                    "text": text,
                    "parse_mode": "Markdown",
                    "reply_markup": reply_markup,
                },
                timeout=10,
            ).json()
            if not sent.get("ok"):
                logger.warning(f"Telegram confirmation send failed: {sent}")
                return False
            msg_id = sent["result"]["message_id"]
        except Exception as exc:
            logger.error(f"Telegram confirmation error: {exc}")
            return False

        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            try:
                params = {"timeout": 15}
                if offset is not None:
                    params["offset"] = offset
                resp = requests.get(f"{self.base_url}/getUpdates", params=params, timeout=20).json()
                for update in resp.get("result", []):
                    offset = update["update_id"] + 1
                    cb = update.get("callback_query")
                    if not cb:
                        continue
                    cb_msg = cb.get("message", {})
                    if str(cb_msg.get("chat", {}).get("id")) != self.chat_id:
                        continue
                    if cb_msg.get("message_id") != msg_id:
                        continue

                    choice = cb.get("data")
                    # Acknowledge the button tap so the loading spinner stops
                    requests.post(
                        f"{self.base_url}/answerCallbackQuery",
                        json={"callback_query_id": cb["id"]},
                        timeout=10,
                    )
                    approved = choice == "approve"
                    status_line = "✅ *Approved — executing order...*" if approved else "❌ *Skipped by operator.*"
                    requests.post(
                        f"{self.base_url}/editMessageText",
                        json={
                            "chat_id": self.chat_id,
                            "message_id": msg_id,
                            "text": f"{text}\n\n{status_line}",
                            "parse_mode": "Markdown",
                        },
                        timeout=10,
                    )
                    return approved
            except Exception as exc:
                logger.warning(f"Telegram polling error: {exc}")
                time.sleep(2)

        self.send_message(f"⏱ *Confirmation timed out ({symbol} {side.upper()}).* Order skipped.")
        return False