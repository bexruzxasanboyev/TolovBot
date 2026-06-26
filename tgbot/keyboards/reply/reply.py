
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from tgbot.keyboards.constants import SEND_PAYMENT_MSG, BTN_CANCEL, SEND_BUY_MSG, \
    SEND_MYDATA_MSG, BTN_CONFIRM, BTN_PHONE


def user_panel(lang) -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardBuilder()

    keyboard.row(
        KeyboardButton(text=SEND_BUY_MSG(lang))
    )

    keyboard.row(
        KeyboardButton(text=SEND_PAYMENT_MSG(lang)),

    )

    return keyboard.as_markup(resize_keyboard=True)


def admin_panel() -> ReplyKeyboardMarkup:
    """Admin panel keyboard for managing content and statistics."""
    keyboard = ReplyKeyboardBuilder()


    keyboard.row(
        KeyboardButton(text="📊 To'lovlar statistikasi"),
        KeyboardButton(text="📊 Savdo statistikasi"),

    )
    keyboard.row(
        KeyboardButton(text="✉️ Sms yuborish"),
        KeyboardButton(text="👥 Mijozlar soni")
    )

    return keyboard.as_markup(resize_keyboard=True)


def confirm_button(lang='uz') -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardBuilder().row(
        KeyboardButton(text=BTN_CONFIRM(lang=lang)), KeyboardButton(text=BTN_CANCEL(lang)),
    )
    keyboard.adjust(2, repeat=True)
    return keyboard.as_markup(resize_keyboard=True)


def back_button(lang='uz') -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardBuilder().row(
        KeyboardButton(text=BTN_CANCEL(lang)),
    )
    return keyboard.as_markup(resize_keyboard=True)


from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def phone_button(lang) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text=f"{BTN_PHONE(lang=lang)}", request_contact=True)]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

