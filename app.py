from flask import Flask, request, jsonify
import openai
import os
import json
from datetime import datetime

app = Flask(__name__)

# 🔑 API KEY
openai.api_key = os.getenv("OPENAI_API_KEY")

# 📦 قاعدة بيانات بسيطة (ملف)
ORDERS_FILE = "orders.json"

# 🛍️ منتجات المتجر
PRODUCTS = """
🌸 منتجات متجر لمسة أوركيد:

1. هدية أكريليك مخصصة - 10$
2. بوكس ورد فاخر - 15$
3. طباعة صور - 5$
4. هدايا مناسبات (حسب الطلب)

💬 يمكنك طلب أي منتج بكتابة اسمه
"""

# 🧠 برومبت الذكاء
SYSTEM_PROMPT = f"""
أنت موظف مبيعات محترف في متجر "لمسة أوركيد".

مهامك:
- الرد على العملاء بأسلوب لبق وودود
- استخدام إيموجي بشكل خفيف
- عرض المنتجات عند السؤال
- إقناع العميل بالشراء
- إذا أراد العميل الطلب، اطلب:
  (الاسم + العنوان + المنتج)

معلومات المنتجات:
{PRODUCTS}
"""

# 📂 تحميل الطلبات
def load_orders():
    if not os.path.exists(ORDERS_FILE):
        return []
    with open(ORDERS_FILE, "r") as f:
        return json.load(f)

# 💾 حفظ الطلب
def save_order(order):
    orders = load_orders()
    orders.append(order)
    with open(ORDERS_FILE, "w") as f:
        json.dump(orders, f, indent=4)

# 🧠 توليد رد
def generate_reply(message):
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message}
        ]
    )
    return response.choices[0].message.content

# 🔗 Webhook (للاستقبال من واتساب/إنستغرام)
@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    user_message = data.get("message", "")

    # 🛒 إذا فيه طلب
    if "طلب" in user_message or "اريد" in user_message:
        order = {
            "message": user_message,
            "date": str(datetime.now())
        }
        save_order(order)

    reply = generate_reply(user_message)

    return jsonify({
        "reply": reply
    })

# 📊 عرض الطلبات (لوحة بسيطة)
@app.route('/orders', methods=['GET'])
def get_orders():
    return jsonify(load_orders())

# 🟢 فحص السيرفر
@app.route('/')
def home():
    return "Orchid Bot is Running 🌸"

# 🚀 تشغيل
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)