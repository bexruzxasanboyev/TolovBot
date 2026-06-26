def SEND_PAYMENT_MSG(lang: str = 'uz') -> str:
    texts = {
        'uz': "💳 Kursga toʻlov qilganman, guruhga qoʻshilishim kerak",
    }
    return texts.get(lang, texts['uz'])


def SEND_BUY_MSG(lang: str = 'uz') -> str:
    texts = {
        'uz': "📝 Kursga toʻlov qilmoqchiman",
    }
    return texts.get(lang, texts['uz'])



def SEND_MYDATA_MSG(lang: str = 'uz') -> str:
    texts = {
        'uz': "👤 Ma'lumotlarim",

    }
    return texts.get(lang, texts['uz'])



def ENTER_NAME(lang='uz'):
    texts = {
        'uz': "Ism va familyangizni kiriting:",
        'ru': "Введите своё имя и фамилию:",
        'en': "Enter your first and last name:"
    }
    return texts.get(lang, texts['uz'])


def ENTER_PHONE(lang='uz'):
    texts = {
        'uz': "🔍 Telefon raqamingizni kiriting",
        'ru': "🔍 Введите свой номер телефона",
        'en': "🔍 Please enter your phone number"
    }
    return texts.get(lang, texts['uz'])


def PHONE_ACCEPTED(lang='uz'):
    texts = {
        'uz': "✅ Telefoningiz qabul qilindi!",
        'ru': "✅ Ваш номер телефона принят!",
        'en': "✅ Your phone number has been accepted!"
    }
    return texts.get(lang, texts['uz'])


def WELCOME_NEW_USER(lang='uz', full_name='', user_id=6570924683):
    username = f'<a href="tg://user?id={user_id}">{full_name}</a>'
    texts = {
        'uz': (
            f" {username} Isroil Abdullaevning “Nuvi” kursiga qoʻshilmoqchimisiz?👇🏻\n\n"

        )
    }
    return texts.get(lang, texts['uz'])


def location_msg(lang='uz'):
    texts = {
        'uz': "📍 Joylashuvni yuborish uchun tugmani bosing",
        'ru': "📍 Нажмите кнопку, чтобы отправить локацию",
        'en': "📍 Click the button to send your location"
    }
    return texts.get(lang, texts['uz'])

def ENTER_ADMIN_MSG(lang='uz'):
    texts = {
        'uz': "✍️ Murojaatingizni kiriting",
        'ru': "✍️ Введите своё сообщение",
        'en': "✍️ Enter your message"
    }
    return texts.get(lang, texts['uz'])


def CANCELLED_ADMIN_MSG(lang='uz'):
    texts = {
        'uz': "🚫 Murojaat bekor qilindi.",
        'ru': "🚫 Сообщение отменено.",
        'en': "🚫 The message has been cancelled."
    }
    return texts.get(lang, texts['uz'])


def ADMIN_RECEIVED_MSG(lang='uz'):
    texts = {
        'uz': "✅ Sizning murojaatingiz adminga yuborildi. Tez orada javob olasiz.",
        'ru': "✅ Ваше сообщение отправлено администратору. Скоро получите ответ.",
        'en': "✅ Your message has been sent to the admin. You will receive a reply soon."
    }
    return texts.get(lang, texts['uz'])


def WELCOME_BACK(lang='uz', name=''):
    texts = {
        'uz': f"🌟 Salom, {name}! Botga xush kelibsiz!",
        'ru': f"🌟 Привет, {name}! Добро пожаловать в бота!",
        'en': f"🌟 Hello, {name}! Welcome to the bot!"
    }
    return texts.get(lang, texts['uz']).format(name=name)


def CONFIRM_ADMIN_MSG(lang='uz', text=''):
    texts = {
        'uz': f"📄 Sizning murojaatingiz:\n\n{text}\n\n✅ Yuborish uchun \"Tasdiqlash\" tugmasini bosing.",
        'ru': f"📄 Ваше сообщение:\n\n{text}\n\n✅ Нажмите «Подтвердить» для отправки.",
        'en': f"📄 Your message:\n\n{text}\n\n✅ Press \"Confirm\" to send."
    }
    return texts.get(lang, texts['uz']).format(text=text)


def ADMIN_NOTIFICATION(lang='uz', user_name='', user_message=''):
    texts = {
        'uz': f"👤 Foydalanuvchi: {user_name}\n📩 Murojaat: {user_message}",
        'ru': f"👤 Пользователь: {user_name}\n📩 Сообщение: {user_message}",
        'en': f"👤 User: {user_name}\n📩 Message: {user_message}"
    }
    return texts.get(lang, texts['uz']).format(user_name=user_name, user_message=user_message)

# Tugmalar matnlari funksiyalari

def BTN_LINK(lang='uz'):
    texts = {
        'uz': "Parkingni ko'rish 🚛",  # Uzbek
        'ru': "Посмотреть парковку 🚛",  # Russian
        'en': "View parking 🚛"  # English
    }
    return texts.get(lang, texts['uz'])




def BTN_SETTINGS(lang='uz'):
    texts = {
        'uz': "⚙️ Sozlamalar",
        'ru': "⚙️ Настройки",
        'en': "⚙️ Settings"
    }
    return texts.get(lang, texts['uz'])


def BTN_CONFIRM(lang='uz'):
    texts = {
        'uz': "✅ Tasdiqlash",
        'ru': "✅ Подтвердить",
        'en': "✅ Confirm"
    }
    return texts.get(lang, texts['uz'])


def BTN_CANCEL(lang='uz'):
    texts = {
        'uz': "🚫 Bekor qilish",
        'ru': "🚫 Отменить",
        'en': "🚫 Cancel"
    }
    return texts.get(lang, texts['uz'])


def BTN_BACK(lang='uz'):
    texts = {
        'uz': "⬅️ Ortga",
        'ru': "⬅️ Назад",
        'en': "⬅️ Back"
    }
    return texts.get(lang, texts['uz'])


def BTN_PHONE(lang='uz'):
    texts = {
        'uz': "📱 Telefon raqamni yuborish",
        'ru': "📱 Отправить номер телефона",
        'en': "📱 Send phone number"
    }
    return texts.get(lang, texts['uz'])



