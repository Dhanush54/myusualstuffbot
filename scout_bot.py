import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from google import genai
from google.genai import types
from datetime import datetime

# ENV VARIABLES (set in Render later)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

def event_prompt():
    return f"""
Search for ALL events in Mysore (Mysuru), India happening THIS WEEK and NEXT WEEK.
Include tech, cultural, fun, workshops, shows, anything.

For each event:
- Event Name
- Date & Time
- Full Address
- Phone (if available)
- Cost (if available)

Be accurate.
"""

def movie_prompt():
    return f"""
Find ALL movies currently running in Mysore and Bangalore theatres.

Only include currently running movies (today/tomorrow).

Format:

MYSORE:
- Movie [Language]

BANGALORE:
- Movie [Language]
"""

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.upper()

    if "#SCOUT" in text:
        await update.message.reply_text("🔍 Searching...")

        # EVENTS
        events = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=event_prompt(),
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        )

        # MOVIES
        movies = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=movie_prompt(),
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        )

        msg = f"🗓️ SCOUT RESULT\n\n🎉 EVENTS:\n{events.text}\n\n🎬 MOVIES:\n{movies.text}"

        for i in range(0, len(msg), 4000):
            await update.message.reply_text(msg[i:i+4000])

    else:
        await update.message.reply_text("Send #SCOUT")

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT, handle))

app.run_polling()
