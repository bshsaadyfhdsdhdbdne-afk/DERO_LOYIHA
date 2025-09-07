import os
import telebot
from googletrans import Translator
from openai import OpenAI
import yt_dlp

# 🔑 Tokenlar
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = OpenAI(api_key=OPENAI_API_KEY)
translator = Translator()

# /start komandasi
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message,
        "👋 Salom! Men AI botman.\n\n"
        "✍️ Oddiy yoz → AI javob qaytaradi\n"
        "🌍 /tarjima <matn> → Tarjima qiladi\n"
        "🎵 /musiqa <link yoki so‘z> → Musiqa yuklab olish\n"
        "🎬 /video <link> → Video yuklab olish"
    )

# Tarjima komandasi
@bot.message_handler(commands=['tarjima'])
def translate_text(message):
    text = message.text.replace('/tarjima', '').strip()
    if not text:
        bot.reply_to(message, "❗ Tarjima uchun matn yuboring. Masalan: `/tarjima Hello`")
        return
    translation = translator.translate(text, dest='uz')
    bot.reply_to(message, f"🌍 Tarjima:\n{text} → {translation.text}")

# Musiqa yuklash
@bot.message_handler(commands=['musiqa'])
def download_music(message):
    query = message.text.replace('/musiqa', '').strip()
    if not query:
        bot.reply_to(message, "❗ Musiqa uchun YouTube havolasi yuboring.")
        return

    bot.reply_to(message, "🎵 Yuklanmoqda, biroz kuting...")

    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': 'music.%(ext)s',
            'noplaylist': True,
            'quiet': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            filename = ydl.prepare_filename(info)
            mp3_file = filename.replace(".webm", ".mp3").replace(".m4a", ".mp3")

            # Faqat audio fayl
            os.rename(filename, mp3_file)
            with open(mp3_file, 'rb') as audio:
                bot.send_audio(message.chat.id, audio)

            os.remove(mp3_file)

    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik: {e}")

# Video yuklash
@bot.message_handler(commands=['video'])
def download_video(message):
    query = message.text.replace('/video', '').strip()
    if not query:
        bot.reply_to(message, "❗ Video uchun YouTube havolasi yuboring.")
        return

    bot.reply_to(message, "🎬 Yuklanmoqda, biroz kuting...")

    try:
        ydl_opts = {
            'format': 'best',
            'outtmpl': 'video.%(ext)s',
            'noplaylist': True,
            'quiet': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            filename = ydl.prepare_filename(info)

            with open(filename, 'rb') as video:
                bot.send_video(message.chat.id, video)

            os.remove(filename)

    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik: {e}")

# AI javoblari
@bot.message_handler(func=lambda message: True)
def chat_with_ai(message):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": message.text}],
            max_tokens=300
        )
        reply = response.choices[0].message.content
        bot.reply_to(message, reply)
    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik: {e}")

print("🤖 Bot ishlamoqda...")
bot.polling()