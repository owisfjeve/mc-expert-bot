import telebot
from groq import Groq
import base64
import time
import os
from flask import Flask
from threading import Thread

# --- إعداد نظام الحفاظ على استمرارية السيرفر (Flask) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot is Running Securely!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- إحضار المفاتيح السرية من إعدادات السيرفر (Render) ---
# تأكد انك اضفتها في خانة Environment Variables في موقع Render
TELE_TOKEN = os.environ.get('TELE_TOKEN')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(TELE_TOKEN)

print("--- 🛠️ بوت خبير ماين كرافت (النسخة الآمنة) جاهز للعمل ---")

# 1. معالجة الصور (إصلاح شامل لتحليل الصور)
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    try:
        # إشعار المستخدم أن العمل جاري
        bot.send_chat_action(m.chat.id, 'upload_photo')
        
        # الحصول على رابط الصورة وتحميلها
        file_info = bot.get_file(m.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # تحويل الصورة إلى Base64
        base64_image = base64.b64encode(downloaded_file).decode('utf-8')

        # إرسال الصورة لموديل الرؤية مع معالجة الأخطاء اللغوية
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text", 
                            "text": "أنت خبير تقني محترف في ماين كرافت. حلل هذه الصورة واشرح المشكلة أو القلتش الموجود باللغة العربية الفصحى وقدم الحل التقني المناسب."
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                        }
                    ]
                }
            ],
            model="llama-3.2-11b-vision-preview",
            temperature=0.3, # تقليل الحرارة لزيادة الدقة في التحليل التقني
        )
        
        response_text = chat_completion.choices[0].message.content
        bot.reply_to(m, response_text)
        
    except Exception as e:
        print(f"Vision Error: {e}")
        bot.reply_to(m, "حدث خطأ أثناء معالجة الصورة. قد يكون حجم الصورة كبيراً جداً أو السيرفر مشغول، جرب مرة أخرى.")

# 2. معالجة النصوص (خبير ماين كرافت اللغوي)
@bot.message_handler(func=lambda m: True)
def handle_text(m):
    try:
        bot.send_chat_action(m.chat.id, 'typing')
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    "content": (
                        "أنت خبير محترف في لعبة ماين كرافت بجميع إصداراتها. "
                        "تحدث باللغة العربية السليمة والواضحة. "
                        "قدم نصائح تقنية دقيقة ومختصرة حول المشاكل والسيرفرات."
                    )
                },
                {"role": "user", "content": m.text}
            ],
            model="llama-3.1-8b-instant",
        )
        bot.reply_to(m, chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Text Error: {e}")
        bot.reply_to(m, "عذراً، واجهت مشكلة في معالجة طلبك، أعد إرساله.")

# 3. تشغيل البوت بنظام الحماية من التوقف
if __name__ == "__main__":
    keep_alive() 
    print("✅ البوت يعمل الآن في السحاب...")
    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=20)
        except Exception as e:
            print(f"🔄 إعادة اتصال تلقائي: {e}")
            time.sleep(5)
