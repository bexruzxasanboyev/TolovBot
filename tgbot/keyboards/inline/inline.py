from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton




def answer_button(user_id) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    keyboard.add(
        InlineKeyboardButton(text="💬 Javob berish", callback_data=f'answer {user_id}')
    )

    keyboard.adjust(1, repeat=True)
    return keyboard.as_markup()

def trade_button(user_id) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    keyboard.add(
        InlineKeyboardButton(text="💎 Premium obuna", callback_data=f'trade {user_id}')
    )

    keyboard.adjust(1, repeat=True)
    return keyboard.as_markup()

def message_button(user_id) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    keyboard.add(
        InlineKeyboardButton(text="💬 Xabar yuborish", callback_data=f'message {user_id}'),

    )

    keyboard.adjust(1, repeat=True)
    return keyboard.as_markup()








def payment_method_kb(product_id: str,quantity):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Payme", callback_data=f"pm:payme:{product_id}:{quantity}"),
            # InlineKeyboardButton(text="Click", callback_data=f"pm:click:{product_id}:{quantity}"),

        ]
    ])
    return kb



def products_buttons(products: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()
    i=1
    for product in products:
        keyboard.add(
            InlineKeyboardButton(
                text=f"{i}",
                callback_data=f"number_{i}_{product.id}"
            )
        )
        i+=1

    keyboard.adjust(2)
    return keyboard.as_markup()

def picture_send_button(user_id) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    keyboard.add(
        InlineKeyboardButton(
            text="💳 To‘lov qilish",
            callback_data=f"picture {user_id}",
        ),
        InlineKeyboardButton(
            text="⬅️ Ortga",
            callback_data=f"back {user_id}",
        ),
    )

    keyboard.adjust(1)
    return keyboard.as_markup()


from aiogram.utils.keyboard import InlineKeyboardBuilder

def confirm_payment_button(user_id: int, order_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.button(
        text="✅ Tasdiqlash",
        callback_data=f"confirm_payment {user_id} {order_id}"
    )
    kb.button(
        text="❌ Bekor qilish",
        callback_data=f"cancel_payment {user_id} {order_id}"
    )


    kb.adjust(2, 1)
    return kb.as_markup()

def money_button(user_id: int, order_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.button(
        text="100.000",
        callback_data=f"money {user_id} {order_id} 100"
    )
    kb.button(
        text="200.000",
        callback_data=f"money {user_id} {order_id} 200"
    )
    kb.button(
        text="300.000",
        callback_data=f"money {user_id} {order_id} 300"
    )


    kb.adjust(2, 1)
    return kb.as_markup()



def alarm_button(text,user_id,order_id) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    keyboard.add(
        InlineKeyboardButton(text=f"{text}", callback_data=f'alarm {user_id} {order_id}'),

    )

    keyboard.adjust(1, repeat=True)
    return keyboard.as_markup()
