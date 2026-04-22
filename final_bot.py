import telebot
from groq import Groq
import base64
import time
from flask import Flask
from threading import Thread

# --- إعداد نظام الحفاظ على استمرارية السيرفر (Flask) ---
app = Flask('')

@app.route('/')
def home():
    return "البوت شغال بأفضل حال!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- إعدادات المفاتيح ---
TELE_TOKEN = "8779479405:AAGHUh15j_VFMMmOVBXwwaNapZQfjGUqZSg"
GROQ_API_KEY = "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" 

client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(TELE_TOKEN)

print("--- 🛠️ بوت خبير ماين كرافت (النسخة الاحترافية) بدأ العمل ---")

# 1. معالجة الصور (تحليل لقطات الشاشة والأخطاء)
@bot.message_handler(content_types=['photo'])
def handle_photo(m):
    try:
        bot.send_chat_action(m.chat.id, 'upload_photo')
        file_info = bot.get_file(m.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        base64_image = base64.b64encode(downloaded_file).decode('utf-8')

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text", 
                            "text": "أنت خبير تقني في ماين كرافت. حلل هذه الصورة بدقة، واشرح المشكلة الموجودة باللغة العربية الفصحى السليمة، ثم قدم الحلول التقنية المناسبة سواء كانت لإصدار الجافا أو البيدروك."
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                        }
                    ]
                }
            ],
            model="llama-3.2-11b-vision-preview",
            temperature=0.5,
        )
        bot.reply_to(m, chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Error Vision: {e}")
        bot.reply_to(m, "عذراً، حدث خطأ أثناء تحليل الصورة. تأكد من وضوح اللقطة وحاول مجدداً.")

# 2. معالجة النصوص (الخبير اللغوي والتقني)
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
                        "يجب أن تكون إجاباتك باللغة العربية السليمة، خالية من الأخطاء الإملائية واللغوية. "
                        "قدم نصائح تقنية دقيقة حول القلتشات، السيرفرات، والريدستون بأسلوب واضح ومختصر."
                    )
                },
                {"role": "user", "content": m.text}
            ],
            model="llama-3.1-8b-instant",
        )
        bot.reply_to(m, chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Error Text: {e}")
        bot.reply_to(m, "حدث خطأ فني بسيط في معالجة النص، يرجى المحاولة مرة أخرى.")

# 3. تشغيل البوت
if __name__ == "__main__":
    keep_alive() # تشغيل Flask في الخلفية
    while True:
        try:
            bot.infinity_polling(timeout=25, long_polling_timeout=15)
        except Exception as e:
            print(f"🔄 إعادة اتصال: {e}")
            time.sleep(5)
