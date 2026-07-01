import os
import cv2
import io
import base64
from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import Optional

from telegram import Update, Bot
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, filters

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
AUTHORIZED_USERS = os.environ.get("AUTHORIZED_USERS", "").split(",")  # Telegram user IDs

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

def is_authorized(user_id):
    return str(user_id) in AUTHORIZED_USERS or not AUTHORIZED_USERS[0]

def capture_photo():
    """Capture a photo from the local camera using OpenCV."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None
    ret, frame = cap.read()
    cap.release()
    if not ret:
        return None
    _, buffer = cv2.imencode('.jpg', frame)
    return io.BytesIO(buffer.tobytes())

async def start(update, context):
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized")
        return
    await update.message.reply_text(
        "🔴 Camera Bot Active\n\n"
        "Commands:\n"
        "/photo - Capture a photo\n"
        "/video - Start recording (10s)\n"
        "/status - Check camera status\n"
        "/help - This message"
    )

async def photo(update, context):
    if not is_authorized(update.effective_user.id):
        return
    await update.message.reply_text("📸 Capturing...")
    img_bytes = capture_photo()
    if img_bytes:
        await update.message.reply_photo(photo=img_bytes, caption="Capture success")
    else:
        await update.message.reply_text("❌ Camera not available")

async def status(update, context):
    if not is_authorized(update.effective_user.id):
        return
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        cap.release()
        await update.message.reply_text("✅ Camera is accessible")
    else:
        await update.message.reply_text("❌ Camera not found or inaccessible")

async def error_handler(update, context):
    print(f"Error: {context.error}")

@app.on_event("startup")
async def startup():
    # Verify token on startup
    bot = Bot(token=TOKEN)
    me = await bot.get_me()
    print(f"Bot running: @{me.username}")

@app.post("/webhook")
async def webhook(webhook_data: TelegramWebhook):
    bot = Bot(token=TOKEN)
    update = Update.de_json(webhook_data.__dict__, bot)
    dp = Dispatcher(bot, None, workers=4, use_context=True)
    
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("photo", photo))
    dp.add_handler(CommandHandler("status", status))
    dp.add_handler(CommandHandler("help", start))
    dp.add_error_handler(error_handler)
    
    await dp.process_update(update)
    return {"ok": True}

@app.get("/")
async def index():
    return {"status": "Camera bot running", "endpoints": ["/webhook"]}
