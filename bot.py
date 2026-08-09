from flask import Flask, request, jsonify
from flask_cors import CORS  # <-- أضفنا CORS
import requests
import logging
from datetime import datetime

# ===================== إعدادات البوت =====================
BOT_TOKEN = "8912244476:AAGxgXlgM3yAXUSvu4XSYpmp8ExxcXmURE4"
ADMIN_ID = "6569379530"

# ===================== تهيئة Flask =====================
app = Flask(__name__)
CORS(app)  # <-- السماح بطلبات من أي مصدر (لحل CORS)
logging.basicConfig(level=logging.INFO)

# ===================== دالة الإرسال إلى تليجرام =====================
def send_telegram(text):
    """إرسال رسالة إلى المشرف (زياد) مع تسجيل تفصيلي"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": ADMIN_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            logging.error(f"❌ فشل الإرسال: {response.status_code} - {response.text}")
        else:
            logging.info("✅ تم إرسال الرسالة بنجاح")
        return response.json()
    except Exception as e:
        logging.error(f"❌ خطأ في الاتصال: {e}")
        return None

# ===================== نقاط النهاية =====================
@app.route('/', methods=['GET'])
def home():
    return "✅ البوت يعمل! انتظر طلبات من موقع نادية."

@app.route('/send', methods=['POST', 'OPTIONS'])  # <-- نتعامل مع OPTIONS صراحةً
def receive_from_site():
    if request.method == 'OPTIONS':
        # الرد المسبق لـ CORS (سيتم التعامل معه تلقائياً بواسطة CORS(app))
        return '', 200

    try:
        data = request.get_json()
        if not data or 'message' not in data:
            logging.warning("⚠️ بيانات غير صالحة: %s", data)
            return jsonify({"status": "error", "msg": "بيانات غير صالحة"}), 400

        user_message = data['message'].strip()
        if not user_message:
            logging.warning("⚠️ رسالة فارغة")
            return jsonify({"status": "error", "msg": "الرسالة فارغة"}), 400

        # طباعة الرسالة المستقبَلة في سجل الخادم
        logging.info(f"📩 استلام رسالة: {user_message}")

        # تنسيق الرسالة مع الوقت
        time_now = datetime.now().strftime("%Y-%m-%d %I:%M %p")
        full_text = f"📢 <b>تحديث جديد من نادية</b>\n🕒 {time_now}\n\n{user_message}"

        # إرسال إلى تليجرام
        result = send_telegram(full_text)

        if result and result.get('ok'):
            logging.info("✅ تم إرسالها إلى تليجرام")
            return jsonify({"status": "ok"}), 200
        else:
            logging.error(f"❌ فشل الإرسال إلى تليجرام: {result}")
            return jsonify({"status": "error", "detail": result}), 500

    except Exception as e:
        logging.error(f"❌ خطأ في المعالجة: {e}")
        return jsonify({"status": "error", "msg": str(e)}), 500

# ===================== تشغيل الخادم =====================
if __name__ == '__main__':
    # شغّل على المنفذ 5000
    app.run(host='0.0.0.0', port=5000, debug=True)