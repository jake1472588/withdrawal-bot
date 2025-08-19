import os
import json
import pytz
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from PIL import Image, ImageDraw, ImageFont

# Load config
with open("config.json", "r") as f:
    config = json.load(f)

BOT_TOKEN = config["BOT_TOKEN"]

# Generate receipt image
def generate_receipt(amount, user_time):
    base = Image.open("template.png").convert("RGBA")
    draw = ImageDraw.Draw(base)

    # Font
    font_large = ImageFont.load_default()
    font_small = ImageFont.load_default()

    # Malaysia timezone
    tz = pytz.timezone("Asia/Kuala_Lumpur")
    now = datetime.now(tz)
    time_text = now.strftime("%H:%M")
    date_text = now.strftime("%Y-%m-%d %H:%M:%S")

    # Top-left time
    draw.text((50, 20), time_text, font=font_large, fill="black")

    # Center text
    draw.text((200, 200), f"Withdrawl Details -{amount} USDT", font=font_large, fill="black")

    # Bottom date & amount +1
    draw.text((100, 400), f"{date_text}", font=font_small, fill="black")
    draw.text((200, 300), f"Withdrawl Amount {int(amount)+1} USDT", font=font_large, fill="black")

    output_path = "receipt.png"
    base.save(output_path)
    return output_path

# Command handler
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send command like: /200 to generate receipt")

async def handle_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        amount = int(update.message.text.replace("/", ""))
        file_path = generate_receipt(amount, datetime.now())
        await update.message.reply_photo(photo=open(file_path, "rb"))
    except:
        await update.message.reply_text("Invalid format. Use /200")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler(None, handle_amount))
    app.run_polling()

if __name__ == "__main__":
    main()
