import asyncio

from aiogram import Router, F

from aiogram.filters import StateFilter
from aiogram.filters.command import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from tgbot.keyboards.inline.inline import alarm_button, money_button
from tgbot.misc.add_crm import create_lead_async

admin_check_router = Router()

CHANNEL_ID = '-1003897105624'
GROUP_ID = '-1003875634112'


def number_function(number):
    if 1000000 > number >= 1000:
        return f"{round(number / 1000, 1)}K"
    elif number >= 1000000:
        return f"{round(number / 1000000, 1)}M"
    else:
        return str(number)


@admin_check_router.message(CommandStart(), StateFilter('*'))
async def on_check_admin(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("👋 Admin panelga xush kelibsiz", reply_markup=admin_panel())


@admin_check_router.message(F.text == "👥 Mijozlar soni", StateFilter('*'))
async def on_check_users(msg: Message, state: FSMContext) -> None:
    await state.clear()
    stat_all = await models.Users.all().count()
    text = f"📊 <b>Botning to'liq statistikasi:</b>\n\n"
    text += f"👤 <b>Foydalanuvchilar: {number_function(stat_all)}</b>\n"

    today = datetime.datetime.now(pytz.timezone("Asia/Tashkent"))

    for day in range(7):
        start_of_day = (today - datetime.timedelta(days=day)).replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + datetime.timedelta(days=1)

        # Filter users joined within the date range
        get_statistics = await models.Users.filter(
            joined_at__gte=start_of_day,
            joined_at__lt=end_of_day
        ).count()

        text += f"— {number_function(get_statistics)} ta <b>({start_of_day.strftime('%d-%m-%Y')})</b>\n"

    await msg.answer(text)


# Helper function to validate time format
def validate_time_format(time_str: str) -> bool:
    try:
        hours, minutes = map(int, time_str.split(":"))
        return 0 <= hours < 24 and 0 <= minutes < 60
    except ValueError:
        return False

from aiogram import F
from aiogram.filters import StateFilter

from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InputMediaAudio,
    InputMediaDocument,
    InputMediaPhoto,
    InputMediaVideo,

    Message,
)

from models import models

from tgbot.keyboards.reply.reply import admin_panel, confirm_button, back_button


@admin_check_router.message(F.text == "✉️ Sms yuborish", StateFilter("*"))
async def sms_start(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("Smsni kiriting:", reply_markup=back_button())
    await state.set_state("Sms.State")


@admin_check_router.message(StateFilter("Sms.State"), F.text == "🚫 Bekor qilish")
async def sms_cancel(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("🚫 Bekor qilindi!", reply_markup=admin_panel())


# -------------------- Matnli SMS (Yagona handler) --------------------
@admin_check_router.message(StateFilter("Sms.State"), F.text)
async def sms_text_accept(msg: Message, state: FSMContext) -> None:
    await state.update_data(text_message=msg.text, text_entities=msg.entities)
    await msg.answer(
        text=f"📨 Yuboriladigan SMS:\n\n{msg.text}\n\n✅ Yuborish uchun 'Tasdiqlash' tugmasini bosing.",
        reply_markup=confirm_button(),
    )
    await state.set_state("SmsConfirm.State")


# -------------------- Yakka media (photo/video/document/audio) --------------------
@admin_check_router.message(StateFilter("Sms.State"), F.photo | F.video | F.document | F.audio | F.video_note | F.voice)
async def handle_single_media(message: Message, state: FSMContext) -> None:
    caption = message.caption or ""
    caption_entities = message.caption_entities or []

    if message.photo:
        media = InputMediaPhoto(media=message.photo[-1].file_id, caption=caption, caption_entities=caption_entities)
        await message.answer_photo(photo=media.media, caption=caption, caption_entities=caption_entities)
    elif message.video:
        media = InputMediaVideo(media=message.video.file_id, caption=caption, caption_entities=caption_entities)
        await message.answer_video(video=media.media, caption=caption, caption_entities=caption_entities)
    elif message.document:
        media = InputMediaDocument(media=message.document.file_id, caption=caption, caption_entities=caption_entities)
        await message.answer_document(document=media.media, caption=caption, caption_entities=caption_entities)
    elif message.audio:
        media = InputMediaAudio(media=message.audio.file_id, caption=caption, caption_entities=caption_entities)
        await message.answer_audio(audio=media.media, caption=caption, caption_entities=caption_entities)
    elif message.video_note:
        media = InputMediaAudio(media=message.video_note.file_id, caption=caption, caption_entities=caption_entities)
        await message.answer_video_note(video_note=media.media, caption=caption, caption_entities=caption_entities)
    elif message.voice:
        media = {"type": "voice", "media": message.voice.file_id, "caption": caption,
                 "caption_entities": caption_entities}
        await message.answer_voice(voice=media["media"], caption=caption, caption_entities=caption_entities)

    else:
        await message.answer("⚠️ Ushbu turdagi media qo‘llab-quvvatlanmaydi.")
        return

    await message.answer("✅ Media qabul qilindi!", reply_markup=confirm_button())
    await state.update_data(media=media)
    await state.set_state("SmsConfirm.State")


BATCH_SIZE = 50  # nechta userni bir batchda olish
PAUSE_BETWEEN_MSG = 0.2


async def send_media_to_user(bot, chat_id: int, media, counter: int):
    if isinstance(media, InputMediaPhoto):
        await bot.send_photo(chat_id=chat_id, photo=media.media, caption=f"{media.caption}")
    elif isinstance(media, InputMediaVideo):
        await bot.send_video(chat_id=chat_id, video=media.media, caption=media.caption)
    elif isinstance(media, InputMediaDocument):
        await bot.send_document(chat_id=chat_id, document=media.media, caption=media.caption)
    elif isinstance(media, InputMediaAudio):
        await bot.send_audio(chat_id=chat_id, audio=media.media, caption=media.caption)
    elif isinstance(media, dict) and media.get("type") == "voice":
        await bot.send_voice(
            chat_id=chat_id,
            voice=media["media"],
            caption=media.get("caption"),
            caption_entities=media.get("caption_entities"),
        )


async def distribute_to_users(bot, admin_id: int, data: dict):
    media = data.get("media")
    text_message = data.get("text_message")

    base_qs = models.Users.all()
    total_users = await base_qs.count()

    sent = 0
    offset = 0

    while offset < total_users:
        users_batch = await base_qs.limit(BATCH_SIZE).offset(offset)
        if not users_batch:
            break

        for user in users_batch:
            try:
                chat_id = user.user_id  # ⚠️ muhim: foydalanuvchining real IDsi
                if not chat_id:
                    continue

                if text_message:
                    await bot.send_message(
                        chat_id=chat_id,
                        text=text_message,
                        entities=data.get("text_entities")
                    )
                elif media:
                    await send_media_to_user(bot, chat_id, media, sent)

                sent += 1
                await asyncio.sleep(PAUSE_BETWEEN_MSG)

            except Exception as x:

                await asyncio.sleep(PAUSE_BETWEEN_MSG)
                continue

        offset += BATCH_SIZE

    # Admin userga javob
    await bot.send_message(
        chat_id=admin_id,
        text=f"✅ Reklama tarqatildi: {sent}/{total_users}",
        reply_markup=admin_panel()
    )


@admin_check_router.message(StateFilter("SmsConfirm.State"), F.text == "🚫 Bekor qilish")
async def sms_cancel(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("🚫 Bekor qilindi!", reply_markup=admin_panel())


@admin_check_router.message(StateFilter("SmsConfirm.State"), F.text == "✅ Tasdiqlash")
async def start_broadcasting(message: Message, state: FSMContext):
    data = await state.get_data()  # <-- BU YERDA OLASIZ
    await message.answer("🟡 Sms yuborish boshlandi...", reply_markup=admin_panel())

    # FON ISHLASHI UCHUN state emas, data uzatamiz
    asyncio.create_task(distribute_to_users(message.bot, message.from_user.id, data))

    await state.clear()


@admin_check_router.message(F.text == "📊 Savdo statistikasi", StateFilter('*'))
async def on_check_trade(msg: Message, state: FSMContext) -> None:
    """Mijozlar statistikasini chiqarish."""
    await state.clear()

    # Umumiy savdo soni
    total_orders = await models.Orders.all().count()

    # Statuslar boyicha
    pending_orders = await models.Orders.filter(order_status='pending').all().count()
    completed_orders = await models.Orders.filter(order_status='done').all().count()
    canceled_orders = await models.Orders.filter(order_status='cancelled').all().count()

    text = (
        "<b>📊 Savdo statistikasi</b>\n\n"
        f"👥 Umumiy savdo: <b>{total_orders}</b> ta\n"
        f"🆕 Yangi (pending): <b>{pending_orders}</b> ta\n"
        f"✅ Yakunlangan (completed): <b>{completed_orders}</b> ta\n"
        f"❌ Bekor qilingan (canceled): <b>{canceled_orders}</b> ta"
    )

    await msg.answer(text)


def payments_button(year: int, month: int) -> InlineKeyboardMarkup:
    """Create a keyboard for navigating between months."""
    keyboard = InlineKeyboardBuilder()

    prev_month = (month - 1) if month > 1 else 12
    prev_year = year if month > 1 else year - 1

    next_month = (month + 1) if month < 12 else 1
    next_year = year if month < 12 else year + 1

    keyboard.add(
        InlineKeyboardButton(
            text="⏪",
            callback_data=f'payments_stats {prev_year} {prev_month}'
        ),
        InlineKeyboardButton(
            text="⏩",
            callback_data=f'payments_stats {next_year} {next_month}'
        ),
    )

    keyboard.adjust(2, repeat=True)
    return keyboard.as_markup()


months_uz = {
    1: "Yanvar",
    2: "Fevral",
    3: "Mart",
    4: "Aprel",
    5: "May",
    6: "Iyun",
    7: "Iyul",
    8: "Avgust",
    9: "Sentabr",
    10: "Oktabr",
    11: "Noyabr",
    12: "Dekabr"
}
from collections import Counter
import datetime
import pytz


@admin_check_router.message(F.text == "📊 To'lovlar statistikasi")
async def on_check_payment(msg: Message, state: FSMContext) -> None:
    await state.clear()

    tz = pytz.timezone("Asia/Tashkent")
    today = datetime.datetime.now(pytz.timezone("Asia/Tashkent"))
    year, month = today.year, today.month

    start_of_month = datetime.datetime(year, month, 1, tzinfo=tz)
    if month == 12:
        end_of_month = datetime.datetime(year + 1, 1, 1, tzinfo=tz) - datetime.timedelta(seconds=1)
    else:
        end_of_month = datetime.datetime(year, month + 1, 1, tzinfo=tz) - datetime.timedelta(seconds=1)

    monthly_payments = await models.Orders.filter(
        order_status="done",
        created_at__gte=start_of_month,
        created_at__lte=end_of_month,
    ).count()

    text = (
        f"📊 <b>{year}-yil {months_uz.get(month)} oyi uchun to‘lovlar statistikasi</b>\n\n"
        f"📅 {start_of_month.strftime('%d')} - {end_of_month.strftime('%d')} oralig‘ida: "
        f"<b>{monthly_payments}</b> ta\n\n"
    )

    payments = await models.Orders.filter(
        order_status="done",
        created_at__gte=start_of_month,
        created_at__lte=end_of_month,
    )

    type_counts = Counter(float(p.price) for p in payments)  # price float/decimal bo‘lishi mumkin
    for index, (amount, count) in enumerate(type_counts.items(), start=1):
        text += f"{index}) {amount:,.0f} so'm — {count} ta\n"

    await msg.answer(text, parse_mode="HTML", reply_markup=payments_button(year, month))


@admin_check_router.callback_query(F.data.startswith("payments_stats"))
async def on_payments_stats_callback(query: CallbackQuery) -> None:
    _, year, month = query.data.split()
    year, month = int(year), int(month)
    await send_monthly_statistics(query.message, year, month)


async def send_monthly_statistics(msg: Message, year: int, month: int) -> None:
    tz = pytz.timezone("Asia/Tashkent")

    start_of_month = datetime.datetime(year, month, 1, tzinfo=tz)
    if month == 12:
        end_of_month = datetime.datetime(year + 1, 1, 1, tzinfo=tz) - datetime.timedelta(seconds=1)
    else:
        end_of_month = datetime.datetime(year, month + 1, 1, tzinfo=tz) - datetime.timedelta(seconds=1)

    monthly_payments = await models.Orders.filter(
        order_status="done",
        created_at__gte=start_of_month,
        created_at__lte=end_of_month,
    ).count()

    text = (
        f"📊 <b>{year}-yil {months_uz.get(month)} oyi uchun to‘lovlar statistikasi</b>\n\n"
        f"📅 {start_of_month.strftime('%d')} - {end_of_month.strftime('%d')} oralig‘ida: "
        f"<b>{monthly_payments}</b> ta\n\n"
    )

    payments = await models.Orders.filter(
        order_status="done",
        created_at__gte=start_of_month,
        created_at__lte=end_of_month,
    )

    type_counts = Counter(float(p.price) for p in payments)
    for index, (amount, count) in enumerate(type_counts.items(), start=1):
        text += f"{index}) {amount:,.0f} so'm — {count} ta\n"

    await msg.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=payments_button(year, month),
    )


from aiogram import F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder


# -------------------------
# STATE
# -------------------------
class DayState(StatesGroup):
    waiting_day = State()


# -------------------------
# HELPERS
# -------------------------
async def _get_user_and_order(user_id: int, order_id: int):
    order = await models.Orders.get_or_none(id=order_id)
    user = await models.Users.get_or_none(user_id=user_id)
    return user, order


class ConfirmPaymentState(StatesGroup):
    waiting_for_price = State()


# =========================
# CONFIRM PAYMENT BOSILDI
# =========================
@admin_check_router.callback_query(F.data.startswith("confirm_payment"))
async def confirm_payment(call: CallbackQuery, state: FSMContext):
    try:
        _, user_id, order_id = call.data.split()
        user_id, order_id = int(user_id), int(order_id)
    except Exception:
        await call.answer("Noto‘g‘ri so‘rov", show_alert=True)
        return

    # state ga saqlaymiz
    await state.update_data(user_id=user_id, order_id=order_id)
    await state.set_state(ConfirmPaymentState.waiting_for_price)
    await call.message.edit_reply_markup(reply_markup=alarm_button(text="✅ Tasdiqlandi",user_id=user_id,order_id=order_id))
    await call.message.answer(
        "💰 Summani tanlang yoki boshqa summa kiriting (faqat raqam):",
        reply_markup=money_button(user_id, order_id)
    )

    await call.answer()


# =========================
# INLINE ORQALI SUMMA TANLANDI
# =========================
@admin_check_router.callback_query(
    F.data.startswith("money"),
    ConfirmPaymentState.waiting_for_price
)
async def select_money(call: CallbackQuery, state: FSMContext):
    try:
        _, user_id, order_id, amount = call.data.split()
        user_id = int(user_id)
        order_id = int(order_id)
        amount = int(amount)
    except Exception:
        await call.answer("Xatolik", show_alert=True)
        return

    order = await models.Orders.get_or_none(id=order_id)
    if not order:
        await call.answer("Buyurtma topilmadi", show_alert=True)
        return

    price = amount * 1000
    user = await models.Users.filter(user_id=user_id).first()
    order.price = price
    order.order_status = "done"
    await order.save()

    await call.message.edit_text(
        f"✅ To‘lov tasdiqlandi.\n💰 Summa: {price:,} so‘m"
    )

    await add_user_to_channel(bot=call.bot, user_id=user_id,channel_id=CHANNEL_ID)
    await add_user_to_group(bot=call.bot, user_id=user_id,channel_id=GROUP_ID)

    await create_lead_async(name=user.name,price=price)

    await state.clear()
    await call.answer()


# =========================
# ADMIN QO‘LDA SUMMA YOZDI
# =========================
@admin_check_router.message(
    ConfirmPaymentState.waiting_for_price
)
async def custom_price_handler(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❗ Iltimos faqat raqam kiriting.")
        return

    data = await state.get_data()
    order_id = data.get("order_id")
    user_id = data.get("user_id")

    if not order_id:
        await message.answer("Xatolik yuz berdi.")
        return

    order = await models.Orders.get_or_none(id=order_id)
    if not order:
        await message.answer("Buyurtma topilmadi.")
        return

    price = int(message.text)

    order.price = price
    order.order_status = "done"
    await order.save()

    await message.answer(
        f"✅ To‘lov tasdiqlandi.\n💰 Summa: {price:,} so‘m"
    )

    await message.bot.send_message(
        chat_id=user_id,
        text=f"✅ To‘lov muvaffaqiyatli tasdiqlandi.\n💰 Summa: {price:,} so‘m"
    )

    await add_user_to_channel(bot=message.bot, user_id=user_id, channel_id=CHANNEL_ID)
    await add_user_to_group(bot=message.bot, user_id=user_id, channel_id=GROUP_ID)

    user = await models.Users.filter(user_id=user_id).first()
    await create_lead_async(name=user.name, price=price)
    await state.clear()


# =========================
# CANCEL PAYMENT
# =========================
@admin_check_router.callback_query(F.data.startswith("cancel_payment"))
async def cancel_payment(call: CallbackQuery):
    try:
        _, user_id, order_id = call.data.split()
        user_id, order_id = int(user_id), int(order_id)
    except Exception:
        await call.answer("Noto‘g‘ri so‘rov", show_alert=True)
        return

    order = await models.Orders.get_or_none(id=order_id)
    if not order:
        await call.answer("Buyurtma topilmadi", show_alert=True)
        return

    order.order_status = "cancelled"
    await order.save()

    await call.message.edit_text("❌ To‘lov bekor qilindi.")

    await call.message.bot.send_message(
        chat_id=user_id,
        text="❌ To‘lov bekor qilindi.\n📞 Aloqa uchun: +998781137044"
    )

    await call.answer()


@admin_check_router.callback_query(F.data.startswith("alarm"), StateFilter("*"))
async def show_order_alarm(call: CallbackQuery, state: FSMContext) -> None:
    try:
        _, user_id, order_id = call.data.split()
        user_id, order_id = int(user_id), int(order_id)
    except ValueError:
        await call.answer("Noto‘g‘ri so‘rov", show_alert=True)
        return

    user, order = await _get_user_and_order(user_id, order_id)
    if not user or not order:
        await call.answer("Maʼlumot topilmadi", show_alert=True)
        return

    text = (
        f"🆔 Buyurtma ID: {order.id}\n"
        f"👤 Mijoz: {user.name} ({user.user_id})\n"
        f"📞 Telefon raqam: {user.phone}\n"
        f"📞 Qo'shimcha raqam: {user.additional_phone}\n"
        f"📅 Sana: {order.created_at:%Y-%m-%d %H:%M:%S}"
    )

    await call.answer(
        text=text,
        parse_mode='HTML',
        show_alert=True)

    await call.answer()


from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


async def add_user_to_channel(bot: Bot, user_id: int, channel_id: str) -> str | None:
    """
    1) Kanal uchun 1 martalik invite link yaratadi (member_limit=1)
    2) Userga inline button bilan yuboradi
    """
    try:
        invite = await bot.create_chat_invite_link(
            chat_id=channel_id,
            member_limit=1,
            creates_join_request=False,
        )

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔗 Kanalga kirish", url=invite.invite_link)]
            ]
        )

        await bot.send_message(
            chat_id=user_id,
            text="📩 Siz uchun yopiq kanalga kirish havolasi tayyor!",
            reply_markup=kb,
        )

        return invite.invite_link

    except Exception as e:
        # logging ishlatsangiz yaxshi (print emas)
        print(f"Invite link yaratishda/yuborishda xatolik: {e}")
        return None


async def add_user_to_group(bot: Bot, user_id: int, channel_id: str) -> str | None:
    """
    1) Kanal uchun 1 martalik invite link yaratadi (member_limit=1)
    2) Userga inline button bilan yuboradi
    """
    try:
        invite = await bot.create_chat_invite_link(
            chat_id=channel_id,
            member_limit=1,
            creates_join_request=False,
        )

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔗 Guruhga kirish", url=invite.invite_link)]
            ]
        )

        await bot.send_message(
            chat_id=user_id,
            text="📩 Siz uchun yopiq guruhga kirish havolasi tayyor!",
            reply_markup=kb,
        )

        return invite.invite_link

    except Exception as e:
        # logging ishlatsangiz yaxshi (print emas)
        print(f"Invite link yaratishda/yuborishda xatolik: {e}")
        return None

