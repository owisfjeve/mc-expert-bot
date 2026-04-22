import telebot
from groq import Groq
import base64
import time
import os
import io
from PIL import Image
from flask import Flask
from threading import Thread

# --- 1. إعداد سيرفر Flask المتوافق مع Render ---
app = Flask('')

@app.route('/')
def home():
    return "Minecraft Expert Bot is Online & Clean!"

def run():
    # Render يرسل البورت تلقائياً عبر متغير PORT، وإذا لم يجده يستخدم 10000
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    # استخدام daemon لضمان إغلاق السيرفر مع إغلاق البرنامج
    t = Thread(target=run)
    t.daemon = True
    t.start()

# --- 2. إعدادات المفاتيح والعملاء ---
TELE_TOKEN = os.environ.get('TELE_TOKEN')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(TELE_TOKEN)

print("--- 🛠️ تم تشغيل نسخة 2026 المستقرة ---")

# --- 3. معالجة الصور (رؤية ماين كرافت) ---
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    try:
        bot.send_chat_action(m.chat.id, 'upload_photo')
        
        # تحميل وتحويل الصورة
        file_info = bot.get_file(m.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # معالجة الصورة باستخدام Pillow لتجنب مشاكل الحجم والتنسيق
        img = Image.open(io.BytesIO(downloaded_file))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # تصغير الصورة لضمان سرعة الاستجابة في Groq
        img.thumbnail((800, 800))
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG", quality=85)
        
        base64_image = base64.b64encode(buffered.getvalue()).decode('utf-8')

        # إرسال الصورة لموديل الرؤية
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "أنت خبير تقني في ماين كرافت. حلل الصورة وقدم نصيحة برمجية أو تقنية باللغة العربية."},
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
        bot.reply_to(m, "⚠️ واجهت مشكلة في قراءة الصورة. تأكد من جودتها وحاول مجدداً.")

# --- 4. معالجة النصوص (الذكاء الاصطناعي) ---
@bot.message_handler(func=lambda m: True)
def handle_text(m):
    try:
        bot.send_chat_action(m.chat.id, 'typing')
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "أنت مساعد خبير في ماين كرافت (Bedrock & Java). ساعد المتابعين في قناة @minecrafebmods."},
                {"role": "user", "content": m.text}
            ],
            model="llama-3.1-8b-instant",
        )
        bot.reply_to(m, chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Text Error: {e}")
        bot.reply_to(m, "⚠️ السيرفر مشغول حالياً، جرب ترسل سؤالك مرة ثانية.")

# --- 5. تشغيل البوت ---
if __name__ == "__main__":
    keep_alive() # تشغيل سيرفر التمويه
    
    # حلقة تشغيل ذكية تتعامل مع أخطاء الشبكة تلقائياً
    while True:
        try:
            print("🚀 البوت متصل الآن...")
            bot.polling(none_stop=True, interval=0, timeout=20)
        except Exception as e:
            print(f"🔄 محاولة إعادة اتصال بسبب: {e}")
            time.sleep(5)
