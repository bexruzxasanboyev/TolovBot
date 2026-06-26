import re

from aiogram import Router, F
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from ai_func import ai_receipt_reader_async, find_matching_owner, parse_amount_to_float
from models import models
from tgbot.config import Config, load_config

from tgbot.keyboards.constants import *
from tgbot.keyboards.inline.inline import confirm_payment_button
from tgbot.keyboards.reply.reply import user_panel

from io import BytesIO
from aiogram.types import BufferedInputFile

from tgbot.misc.add_crm import create_lead_async
from tgbot.routes.admin.admin_start import add_user_to_channel, add_user_to_group, CHANNEL_ID, GROUP_ID

config: Config = load_config('.env')
ADMINS = config.tg_bot.admin_ids
user_router = Router()

ARXIV = "-1003575575131"
# __________________________START PART________________________________
from aiogram.fsm.state import State, StatesGroup


# FSM uchun state'lar
class RegistrationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_tariff = State()
    waiting_for_additional_phone = State()
    waiting_for_confirmation = State()


# Tariflar va menejer
TARIFFS = ["Standart", "Premium", "VIP"]
MANAGER_USERNAME = "@habeledumenejer"


def tariff_keyboard():
    from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
    return ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(text="Standart"),
            KeyboardButton(text="Premium"),
            KeyboardButton(text="VIP"),
        ]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def payment_instructions(tariff: str) -> str:
    return (
        f"📚 Siz «{tariff}» tarifini tanladingiz.\n\n"
        "✨ To‘lovni amalga oshirish qadamlari:\n\n"
        "1-qadam. To‘lov usulini tanlang:\n\n"
        "1-usul (QR-kod orqali): Quyidagi QR-kodni istalgan to‘lov ilovasi "
        "(Click, Payme, Uzum) orqali skaner qiling. Ekranda \"Dilafroz Fayzullayevna\" "
        "ismi chiqqach, tarifingizga mos summani kiritib, to‘lovni amalga oshiring.\n\n"
        "2-usul (Ilova ichidan qidiruv): Click yoki Payme ilovasiga kirib, qidiruv joyiga "
        "\"Dilafroz Fayzullayevna\" deb yozing. Chiqqan xizmatga ism-familiyangiz hamda "
        "telefon raqamingizni kiritib, kerakli tarifni tanlang va to‘lovni bajaring.\n\n"
        "3-usul\n"
        "🔵 Click ilovasidan to‘lash uchun ustiga bosing 👇🏻\n"
        "https://indoor.click.uz/pay?id=070087&t=0\n\n"
        "🔵 Payme ilovasidan to‘lash uchun ustiga bosing 👇🏻\n"
        "https://payme.uz/fallback/merchant/?id=681b2c1d544f72a6a58ac8ca\n\n"
        "Chek tashlaganingizdan so‘ng guruhga link beramiz.\n\n"
        "2-qadam. Tasdiqlash:\n"
        f"To‘lov amalga oshirilganidan so‘ng, chekni (skrinshotni) administratorimiz — "
        f"{MANAGER_USERNAME} profiliga yuboring.\n\n"
        "📬 Menejer to‘lovni tasdiqlagach, sizga yopiq kanal havolasini taqdim etadi. "
        "Darslar boshlanguniga qadar barcha muhim ma’lumotlar va e’lonlar aynan o‘sha "
        "kanalda berib boriladi."
    )


@user_router.message(CommandStart(), StateFilter('*'))
async def on_start_command(msg: Message, state: FSMContext) -> None:
    await state.clear()
    user = await models.Users.filter(user_id=msg.from_user.id).first()

    if not user:
        # Yangi foydalanuvchi - ro'yxatdan o'tkazish jarayonini boshlash
        await msg.answer(
            "Assalomu alaykum, Isroil Abdullayevning rasmiy botiga xush kelibsiz.\n\n"
            "📝 1. Ism va familiyangiz? (Masalan: Mirjaxon Mirzayev)",
            parse_mode="HTML"
        )
        await state.set_state(RegistrationStates.waiting_for_name)
    else:
        # Mavjud foydalanuvchi
        await msg.answer(
            WELCOME_NEW_USER(full_name=user.name, user_id=msg.from_user.id),
            parse_mode="HTML", reply_markup=user_panel(lang='uz')
        )


@user_router.message(RegistrationStates.waiting_for_name)
async def process_name(msg: Message, state: FSMContext) -> None:
    # Ismni saqlash
    await state.update_data(name=msg.text)

    # Telefon raqamini so'rash uchun keyboard
    from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await msg.answer(
        "📞 2. Telefon raqamingiz? (Raqamni kiritishingiz yoki pastdagi "
        "\"Raqamni yuborish\" tugmasini bosishingiz mumkin)",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await state.set_state(RegistrationStates.waiting_for_phone)


@user_router.message(RegistrationStates.waiting_for_phone)
async def process_phone(msg: Message, state: FSMContext) -> None:
    phone_number = None

    # Telefon raqamni olish (contact yoki text)
    if msg.contact:
        phone_number = msg.contact.phone_number
    elif is_valid_phone(msg.text):
        phone_number = msg.text
    else:
        await msg.answer("❌ Iltimos, telefon raqamingizni yuboring!")
        return

    # Ma'lumotlarni state'ga saqlash
    await state.update_data(phone=phone_number)

    # 3-savol: tarif tanlash
    await msg.answer(
        "📚 3. Kursning qaysi tarifida o‘qimoqchisiz? "
        "Iltimos, pastdagi tugmalardan birini tanlang:",
        reply_markup=tariff_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(RegistrationStates.waiting_for_tariff)


@user_router.message(RegistrationStates.waiting_for_tariff)
async def process_tariff(msg: Message, state: FSMContext) -> None:
    # Tarif tugmalardan biri tanlanganini tekshirish
    if not msg.text or msg.text.strip() not in TARIFFS:
        await msg.answer(
            "❌ Iltimos, pastdagi tugmalardan birini tanlang: Standart / Premium / VIP",
            reply_markup=tariff_keyboard(),
        )
        return

    tariff = msg.text.strip()
    await state.update_data(tariff=tariff)

    data = await state.get_data()
    name = data.get("name")
    phone = data.get("phone")

    # Foydalanuvchini bazaga saqlash (mavjud bo'lsa yangilash)
    user, created = await models.Users.get_or_create(
        user_id=msg.from_user.id,
        defaults={"name": name, "phone": phone},
    )
    if not created:
        user.name = name or user.name
        user.phone = phone or user.phone
        await user.save()

    # Adminlarga yangi ariza haqida xabar
    username = f"<a href='tg://user?id={msg.from_user.id}'>{name}</a>"
    admin_text = (
        f"🆕 <b>Yangi ariza</b>\n\n"
        f"👤 Ism: {username}\n"
        f"📞 Telefon: {phone}\n"
        f"📚 Tarif: <b>{tariff}</b>"
    )
    for admin in ADMINS:
        try:
            await msg.bot.send_message(chat_id=admin, text=admin_text, parse_mode="HTML")
        except Exception:
            continue

    # To'lov yo'riqnomasini yuborish
    await msg.answer(
        payment_instructions(tariff),
        reply_markup=ReplyKeyboardRemove(),
        disable_web_page_preview=True,
    )
    # Chek yuborilsa AI/admin oqimi ishlashi uchun
    await state.set_state(ScreenState.waiting_receipt)


# Bekor qilish uchun callback handler
@user_router.callback_query(F.data == "cancel_registration", RegistrationStates.waiting_for_confirmation)
async def cancel_registration(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        """Assalomu alaykum, Isroil Abdullayevning rasmiy botiga xush kelibsiz.

📌 Botdan foydalanish uchun roʻyxatdan oʻtishingiz kerak.

Iltimos, ism-familiyangizni qaytadan kiriting.""",
        parse_mode="HTML"
    )
    await state.set_state(RegistrationStates.waiting_for_name)
    await callback.answer()


# Tasdiqlash callback handler
@user_router.callback_query(F.data == "confirm_registration", RegistrationStates.waiting_for_confirmation)
async def confirm_registration(callback: CallbackQuery, state: FSMContext) -> None:
    # Saqlangan ma'lumotlarni olish
    data = await state.get_data()
    name = data.get('name')
    phone_number = data.get('phone')
    additional_phone = data.get('additional_phone')

    # Bazaga saqlash
    user = await models.Users.create(
        name=name,
        user_id=callback.from_user.id,
        phone=phone_number,
        additional_phone=additional_phone
    )
    await user.save()

    # State'ni tozalash
    await state.clear()

    # Tasdiqlash xabarini o'chirish
    await callback.message.delete()

    # Ro'yxatdan o'tganligi haqida xabar
    await callback.message.answer(
        f"🎉 Ro'yxatdan o'tdingiz!\n\n"
        f"👤 Ism: {name}\n"
        f"📱 Asosiy telefon: {phone_number}\n"
        f"📞 Qo'shimcha telefon: {additional_phone}",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML"
    )

    # Asosiy menyu
    await callback.message.answer(
        WELCOME_NEW_USER(full_name=name, user_id=callback.from_user.id),
        reply_markup=user_panel(lang='uz'),
        parse_mode="HTML"
    )

    await callback.answer()


def is_valid_phone(phone: str) -> bool:
    # Faqat raqamlarni qoldirish
    digits = re.sub(r'\D', '', phone)

    # 9-15 ta raqam bo'lishi kerak
    if len(digits) < 9 or len(digits) > 15:
        return False

    return True

@user_router.message(RegistrationStates.waiting_for_additional_phone)
async def process_additional_phone(msg: Message, state: FSMContext) -> None:
    additional_phone = None

    # Telefon raqamni olish (contact yoki text)
    if msg.contact:
        additional_phone = msg.contact.phone_number
    elif is_valid_phone(msg.text):
        additional_phone = msg.text
    else:
        await msg.answer("❌ Iltimos, telefon raqamingizni yuboring!")
        return

    # Qo'shimcha telefon raqamni state'ga saqlash
    await state.update_data(additional_phone=additional_phone)

    # Saqlangan ma'lumotlarni olish
    data = await state.get_data()
    name = data.get('name')
    phone = data.get('phone')

    # Tasdiqlash uchun inline keyboard
    confirm_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Ha, to'g'ri", callback_data="confirm_registration"),
                InlineKeyboardButton(text="❌ Yo'q, qaytadan", callback_data="cancel_registration")
            ]
        ]
    )

    # Barcha ma'lumotlarni ko'rsatish va tasdiqlashni so'rash
    await msg.answer(
        f"📋 Ma'lumotlaringiz:\n\n"
        f"👤 Ism-familiya: <b>{name}</b>\n"
        f"📱 Asosiy telefon: <b>{phone}</b>\n"
        f"📞 Qo'shimcha telefon: <b>{additional_phone}</b>\n\n"
        f"Ma'lumotlar to'g'rimi?",
        reply_markup=confirm_keyboard,
        parse_mode="HTML"
    )
    await state.set_state(RegistrationStates.waiting_for_confirmation)


def T(key: str, lang: str = "uz") -> str:
    texts = {
        "uz": {
            'choice': "Ajoyib tanlov 😍",
            "not_found": "🚫 Foydalanuvchi topilmadi. Iltimos, avval ro'yxatdan o'ting! 📝",
            "no_product": "❌ Hozircha mavjud mahsulot topilmadi.",
            "err_prefix": "Xato:",
            "err_unknown": "Noma'lum xato yuz berdi.",
            "err_parse": "Server javobini o'qishda xatolik.",
            "pay_btn": "💳 To'lov qilish",
            "order_created": "🛒 Buyurtma yaratildi!",
            "order_id": "ID",
            "order_total": "Summasi",
            "order_method": "To'lov turi",
            "pay_note": "👇🏻 Quyidagi tugmani bosib to'lov qiling. To'lovni amalga oshirganingiz bizga shu zahotiyoq ko'rinadi va sizga xabar keladi",
            "sum_suffix": "so'm",
            "card_text": """Tabriklayman! 🎉
Quyidagi kartalarni biriga toʻlovni amalga oshiring.

💳 To'lov uchun karta ma'lumotlari:

• HUMO: 9860170104893558  
Isroiljon Abdullayev  

• UZCARD: 5614681603573530  
Isroiljon Abdullayev  

• VISA: 4023060218786308  
Isroiljon Abdullayev — $244.32  

🖼 Iltimos, to'lovni amalga oshirib, to'lov chekini (screenshot) yuboring.
"""
        },

    }
    return texts.get(lang, texts["uz"]).get(key, key)


ORDER_STATUS_LABELS = {
    "pending": "🕒 Jarayonda",
    "done": "✅ Tasdiqlandi",
    "cancelled": "❌ Bekor qilindi",
}


def format_sum_uzs(value) -> str:
    try:
        return f"{int(value):,}".replace(",", " ")
    except Exception:
        return str(value)


@user_router.message(F.text == "💳 Kursga toʻlov qilganman, guruhga qoʻshilishim kerak", StateFilter('*'))
async def on_buy_product(msg: Message, state: FSMContext) -> None:
    await state.clear()
    user = await models.Users.get_or_none(user_id=msg.from_user.id)
    if not user:
        await msg.answer(T("not_found", "uz"))
        return
    username = f"<a href='tg://user?id={msg.from_user.id}'>{user.name}</a>"
    await msg.answer(f"{username}, marhamat to'lov chekingizni (screenshot) yuboring.",
                     reply_markup=ReplyKeyboardRemove())
    await state.set_state(ScreenState.waiting_receipt)


@user_router.message(F.text == "📝 Kursga toʻlov qilmoqchiman", StateFilter('*'))
async def on_buy_product(msg: Message, state: FSMContext) -> None:
    await state.clear()

    user = await models.Users.get_or_none(user_id=msg.from_user.id)
    if not user:
        await msg.answer(T("not_found", "uz"))
        return

    # Mavjud foydalanuvchi uchun ism/telefonni state'ga olib, tarif so'raymiz
    await state.update_data(name=user.name, phone=user.phone)
    await msg.answer(
        "📚 3. Kursning qaysi tarifida o‘qimoqchisiz? "
        "Iltimos, pastdagi tugmalardan birini tanlang:",
        reply_markup=tariff_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(RegistrationStates.waiting_for_tariff)


class ScreenState(StatesGroup):
    waiting_receipt = State()


@user_router.message(F.photo, ScreenState.waiting_receipt)
async def receive_receipt(msg: Message, state: FSMContext) -> None:
    user_id = msg.from_user.id
    user = await models.Users.get_or_none(user_id=user_id)
    if not user:
        await msg.answer(T("not_found", "uz"))
        await state.clear()
        return

    text = """😊 Rahmat, toʻlov chekingiz qabul qilindi.

        To'lovingiz administratorlar tomonidan tekshirilib, tasdiqlangandan so'ng – 48 soat ichida sizga xabar beriladi."""
    await msg.answer(text, parse_mode="HTML", reply_markup=ReplyKeyboardRemove())

    await state.clear()


    photo = msg.photo[-1]
    file = await msg.bot.get_file(photo.file_id)

    image_buffer = BytesIO()
    await msg.bot.download_file(file.file_path, destination=image_buffer)
    image_bytes = image_buffer.getvalue()

    receipt_result = await ai_receipt_reader_async(image_bytes)
    new_order = await models.Orders.create(
        payment_type="cash",
        name=user.name,
        price=0,
        user_id=user_id,
        day=0,
    )
    if not receipt_result.is_receipt:
        username = f"<a href='tg://user?id={user_id}'>{user.name}</a>"
        text = (
            f"❌ <b>Yuborilgan rasm to‘lov cheki emas</b>\n\n"
            f"🆔 Buyurtma ID: <b>{new_order.id}</b>\n"
            f"👤 Mijoz: {username}\n"
            f"📞 Telefon raqam: {user.phone}\n"
            f"📞 Qo'shimcha raqam: {user.additional_phone}\n"
            f"📅 Sana: {new_order.created_at:%Y-%m-%d %H:%M:%S}\n\n"
            f"🤖 AI tekshiruvi natijasi: yuborilgan rasm to‘lov cheki sifatida aniqlanmadi."
        )

        photo_msg = await msg.bot.send_photo(
            chat_id=ARXIV,
            photo=photo.file_id,
            caption=text,
            parse_mode="HTML",
        )

        arxiv_message_id = photo_msg.message_id
        new_order.link = arxiv_message_id
        await new_order.save()

        for admin in ADMINS:
            try:
                await msg.bot.copy_message(
                    chat_id=admin,
                    from_chat_id=ARXIV,
                    message_id=arxiv_message_id,
                    reply_markup=confirm_payment_button(user_id, new_order.id),
                )
            except Exception:
                continue
        text = """❌ <b>Yuborilgan rasm to‘lov cheki emas</b>"""
        await msg.answer(text, parse_mode="HTML", reply_markup=ReplyKeyboardRemove())

        await state.clear()
        return

    matched_owner = find_matching_owner(
        to_card=receipt_result.to_card,
        card_owner=receipt_result.card_owner,
    )


    if matched_owner:
        receipt_amount = parse_amount_to_float(receipt_result.amount)
        user = await models.Users.filter(user_id=user_id).first()
        new_order.price=receipt_amount
        new_order.order_status = "done"
        await new_order.save()

        await add_user_to_channel(bot=msg.bot, user_id=user_id, channel_id=CHANNEL_ID)
        await add_user_to_group(bot=msg.bot, user_id=user_id, channel_id=GROUP_ID)

        await create_lead_async(name=user.name, price=receipt_result.amount)
        for admin in ADMINS:
            admin_text = (
                f"✅ <b>To‘lov avtomatik tasdiqlandi</b>\n\n"
                f"🆔 Buyurtma ID: <b>{new_order.id}</b>\n"
                f"👤 Mijoz: {user.name}\n"
                f"📞 Telefon: {user.phone}\n\n"
                f"💰 Summa: <b>{receipt_amount}</b>\n"
                f"💳 Jo'natuvchi karta: {receipt_result.from_card}\n"
                f"💳 Qabul qiluvchi karta: {receipt_result.to_card}\n"
                f"👤 Karta egasi: {receipt_result.card_owner}\n"
                f"🕒 To'lov vaqti: {receipt_result.receipt_time}\n\n"
                f"🤖 AI orqali avtomatik tekshirildi va tasdiqlandi."
            )


            try:
                await msg.bot.send_message(
                    chat_id=admin,
                    text=admin_text,
                    parse_mode="HTML"
                )
            except Exception:
                    continue
    else:
        username = f"<a href='tg://user?id={user_id}'>{user.name}</a>"

        text = (
            f"⚠️ <b>AI chekni to‘liq aniqlay olmadi</b>\n\n"
            f"🆔 Buyurtma ID: <b>{new_order.id}</b>\n"
            f"👤 Mijoz: {username}\n"
            f"📞 Telefon: {user.phone}\n"
            f"📅 Sana: {new_order.created_at:%Y-%m-%d %H:%M:%S}\n\n"
            f"💵 Summa: {receipt_result.amount or 'Aniqlanmadi'}\n"
            f"💳 Jo'natuvchi karta: {receipt_result.from_card}\n"
            f"💳 Qabul qiluvchi karta: {receipt_result.to_card or 'Aniqlanmadi'}\n"
            f"👤 Karta egasi: {receipt_result.card_owner or 'Aniqlanmadi'}\n"
            f"🕒 To'lov vaqti: {receipt_result.receipt_time or 'Aniqlanmadi'}\n\n"
            f"❗ Admin qo‘lda tekshirishi kerak."
        )
        photo_msg = await msg.bot.send_photo(
            chat_id=ARXIV,
            photo=photo.file_id,
            caption=text,
            parse_mode="HTML",
        )

        arxiv_message_id = photo_msg.message_id
        new_order.link = arxiv_message_id
        await new_order.save()

        for admin in ADMINS:
            try:
                await msg.bot.copy_message(
                    chat_id=admin,
                    from_chat_id=ARXIV,
                    message_id=arxiv_message_id,
                    reply_markup=confirm_payment_button(user_id, new_order.id),
                )
            except Exception:
                continue







@user_router.message(ScreenState.waiting_receipt)
async def receive_receipt(msg: Message, state: FSMContext) -> None:
    await msg.answer("Iltimos, faqat rasm formatida yuboring.")
    await state.set_state(ScreenState.waiting_receipt)