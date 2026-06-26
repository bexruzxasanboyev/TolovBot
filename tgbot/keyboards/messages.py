# constants/messages.py

MSG_LINK = ["Link", "Ссылка", "Link"]

MSG_SETTINGS = ["⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"]

MSG_CONFIRM = ["✅ Tasdiqlash", "✅ Подтвердить", "✅ Confirm"]

MSG_CANCEL = ["🚫 Bekor qilish", "🚫 Отменить", "🚫 Cancel"]

MSG_BACK = ["⬅️ Ortga", "⬅️ Назад", "⬅️ Back"]

MSG_SEND_ADMIN = ["📩 Adminga murojaat", "📩 Связаться с администратором", "📩 Contact the admin"]

MSG_PHONE = ["📱 Telefon raqamni yuborish", "📱 Отправить номер телефона", "📱 Send phone number"]
LANG_INDEX = {
    'uz': 0,
    'ru': 1,
    'en': 2
}


import httpx
import json

async def send_create_order(name, phone, link, user_id, address, created_at):
    url = "___"

    payload = {
        "name": name,
        "phone": phone,
        "link": link,
        "user_id": str(user_id),  # string formatga o‘tkazib yuboramiz
        "address": address,
        "created_at": created_at,
    }

    headers = {
        "Content-Type": "application/json"
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        print(e, "error")
        return {"error": str(e)}


# import asyncio
# from datetime import datetime
#
#
# # Biz yozgan funksiyani import qilib olamiz
# # from your_module import send_create_order
#
# async def main():
#     created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#
#     response = await send_create_order(
#         name="Ali Valiyev",
#         phone="+998901234567",
#         link="https://maps.google.com/?q=41.2995,69.2401",
#         user_id=123456789,
#         address="Toshkent, Chilonzor",
#         created_at=created_at
#     )
#
#     print("Server javobi:", response)
#
#
# if __name__ == "__main__":
#     asyncio.run(main())
