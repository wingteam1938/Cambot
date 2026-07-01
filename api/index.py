import os
from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import Optional
from telegram import Update, Bot
from telegram.ext import Dispatcher, CommandHandler

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

app = FastAPI()

class TelegramWebhook(BaseModel):
    update_id: int
    message: Optional[dict] = None
    edited_message: Optional[dict] = None
    channel_post: Optional[dict] = None
    edited_channel_post: Optional[dict] = None
    inline_query: Optional[dict] = None
    chosen_inline_result: Optional[dict] = None
    callback_query: Optional[dict] = None
    shipping_query: Optional[dict] = None
    pre_checkout_query: Optional[dict] = None
    poll: Optional[dict] = None
    poll_answer: Optional[dict] = None

async def start(update, context):
    await update.message.reply_text("Bot is alive! Send /photo to capture.")

async def photo(update, context):
    await update.message.reply_text("Camera capture would happen here on target machine.")

@app.post("/webhook")
async def webhook(webhook_data: TelegramWebhook):
    bot = Bot(token=TOKEN)
    update = Update.de_json(webhook_data.__dict__, bot)
    dp = Dispatcher(bot, None, workers=4, use_context=True)
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("photo", photo))
    await dp.process_update(update)
    return {"ok": True}

@app.get("/")
async def index():
    return {"status": "Bot running"}
