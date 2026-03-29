import os
import telebot
from flask import Flask
from threading import Thread
from openai import OpenAI

# 1. Environment Variables
BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")  # This will be your OpenRouter API Key

# 2. Initialize OpenRouter Client (OpenAI compatible)
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=HF_TOKEN,
)

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Flask route for Render's health check
@app.route('/')
def index():
    return "Bot is running!"

# Telegram Message Handler
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        # Show "typing..." status in Telegram
        bot.send_chat_action(message.chat.id, 'typing')

        # Request to OpenRouter
        response = client.chat.completions.create(
            model="google/gemma-3n-e2b-it:free",
            messages=[
                {"role": "user", "content": message.text}
            ]
        )

        ai_reply = response.choices[0].message.content
        bot.reply_to(message, ai_reply)

    except Exception as e:
        bot.reply_to(message, f"Error: {str(e)}")

# Function to run Flask
def run_flask():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

if __name__ == "__main__":
    # Start Flask in a separate thread
    flask_thread = Thread(target=run_flask)
    flask_thread.start()

    # Start Telegram Bot Polling
    print("Bot is starting...")
    bot.infinity_polling()
