import os
import threading
from flask import Flask
from telethon import TelegramClient, events

# ===============================
# قراءة بيانات API من Environment
# ===============================
api_id = int(os.environ.get("API_ID"))
api_hash = os.environ.get("API_HASH")

# القنوات
source_channel = os.environ.get("SOURCE_CHANNEL")
target_channel = os.environ.get("TARGET_CHANNEL")

# ===============================
# إعداد Flask
# ===============================
app = Flask(__name__)

@app.route('/')
def home():
    return "✅ البوت شغال ومستني بوستات..."

def run_flask():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

# ===============================
# إعداد Telethon
# ===============================
client = TelegramClient("session", api_id, api_hash)

# ===============================
# دالة تعديل النصوص حسب الريبليس
# ===============================
def replace_text(text):
    if not text:
        return text
    # ريبليس 1: رابط التسجيل
    text = text.replace(
        "🔗 رابط التـسجيل في مــوقع 1xBet",
        "رابط التسجيل في موقع 1xBet 💙 https://shorturl.at/1NfUB"
    )
    # ريبليس 2: رابط التطبيق (كل الصيغ الممكنة)
    text = text.replace(
        "📲 رابـط تــحـمــيـل تطبيــــق  1xBet",
        "رابط تطبيق 1xBet 💙 https://shorturl.at/WgZmY"
    )
    text = text.replace(
        "رابـط تــحـمــيـل تطبيــــق  1xBet",
        "رابط تطبيق 1xBet 💙 https://shorturl.at/WgZmY"
    )
    # تعديل رموز الترويج
    text = text.replace("TXAR1", "1x_3399904").replace("KGR5", "1x_3399904")
    return text

# ===============================
# التعامل مع الرسائل الجديدة
# ===============================
@client.on(events.NewMessage(chats=source_channel))
async def handler(event):
    text = event.message.message or None
    media = event.message.media

    # تعديل النصوص
    text = replace_text(text)

    try:
        if media:
            await client.send_file(target_channel, file=media, caption=text)
            print("📩 رسالة (ميديا) اتبعت للقناة الهدف")
        elif text:
            await client.send_message(target_channel, text)
            print("📩 رسالة (نص) اتبعت للقناة الهدف")
    except Exception as e:
        print("❌ حدث خطأ أثناء إرسال الرسالة:", e)

# ===============================
# إرسال آخر رسالة كاختبار عند التشغيل
# ===============================
async def send_last_message():
    try:
        last_msg = await client.get_messages(source_channel, limit=1)
        if last_msg:
            msg = last_msg[0]
            text = msg.message or None
            media = msg.media

            # تعديل النصوص
            text = replace_text(text)

            if media:
                await client.send_file(target_channel, file=media, caption=text)
                print("📩 آخر رسالة (ميديا) اتبعت للقناة الهدف كاختبار")
            elif text:
                await client.send_message(target_channel, text)
                print("📩 آخر رسالة (نص) اتبعت للقناة الهدف كاختبار")
    except Exception as e:
        print("❌ خطأ أثناء إرسال آخر رسالة:", e)

# ===============================
# تشغيل البوت
# ===============================
if __name__ == "__main__":
    # تشغيل Flask في Thread منفصل
    threading.Thread(target=run_flask).start()

    # تشغيل Telethon
    client.start()
    print("✅ Logged in and listening...")

    # إرسال آخر رسالة كاختبار مرة واحدة عند التشغيل
    client.loop.run_until_complete(send_last_message())

    # تشغيل الاستماع للرسائل الجديدة
    client.run_until_disconnected()
