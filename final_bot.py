import telebot
from groq import Groq
import base64
import time
import os
import io
from PIL import Image
from flask import Flask
from threading import Thread

# --- إعداد سيرفر التمويه (Flask) لمنع التوقف ---
app = Flask('')

@app.route('/')
def home():
    return "Minecraft Expert Bot is Online!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- جلب المفاتيح من السيرفر (الأمان أولاً) ---
TELE_TOKEN = os.environ.get('TELE_TOKEN')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(TELE_TOKEN)

print("--- 🛠️ تم تشغيل نسخة 2026 المطورة ---")

# 1. معالجة الصور (تم إصلاح نظام الرؤية)
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    try:
        bot.send_chat_action(m.chat.id, 'upload_photo')
        
        # تحميل الصورة من سيرفرات تيليجرام
        file_info = bot.get_file(m.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # تحسين حجم الصورة لضمان قبولها في Groq (إصلاح مشكلة الصور)
        img = Image.open(io.BytesIO(downloaded_file))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # تصغير الصورة قليلاً لسرعة المعالجة
        img.thumbnail((800, 800))
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG")
        
        # تحويل إلى Base64
        base64_image = base64.b64encode(buffered.getvalue()).decode('utf-8')

        # إرسال التحليل لموديل الرؤية Llama 3.2 Vision
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text", 
                            "text": "أنت خبير ماين كرافت. حلل هذه الصورة واشرح المشكلة (سواء كانت قلتش، خطأ في الكود، أو استفسار عن بناء) باللغة العربية وقدم الحل."
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                        }
                    ]
                }
            ],
            model="llama-3.2-11b-vision-preview",
        )
        
        bot.reply_to(m, chat_completion.choices[0].message.content)
        
    except Exception as e:
        print(f"Vision Error: {e}")
        bot.reply_to(m, "❌ واجهت مشكلة في تحليل هذه الصورة، تأكد من وضوحها وحاول مرة أخرى.")

# 2. معالجة النصوص (الذكاء الاصطناعي)
@bot.message_handler(func=lambda m: True)
def handle_text(m):
    try:
        bot.send_chat_action(m.chat.id, 'typing')
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    "content": "أنت مساعد خبير في ماين كرافت. وظيفتك مساعدة اللاعبين في المشاكل التقنية، السيرفرات، والبرمجة باللغة العربية."
                },
                {"role": "user", "content": m.text}
            ],
            model="llama-3.1-8b-instant",
        )
        bot.reply_to(m, chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Text Error: {e}")
        bot.reply_to(m, "⚠️ السيرفر مشغول حالياً، جرب ترسل سؤالك مرة ثانية.")

# 3. التشغيل المستمر
if __name__ == "__main__":
    keep_alive() 
    print("🚀 البوت شغال الآن على سيرفر Render!")
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=30)
        except Exception as e:
            print(f"🔄 Reconnecting... {e}")
            time.sleep(5)
