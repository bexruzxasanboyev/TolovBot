from aiogram import Dispatcher, Router, F

from tgbot.config import Config
from tgbot.routes.admin.admin_start import admin_check_router
from tgbot.routes.user.user_start import user_router


def register_all_routes(dp: Dispatcher, config: Config) -> None:
    master_router = Router()
    admin_router = Router()
    dp.include_router(master_router)

    master_router.include_router(admin_router)
    # Administrator routers
    master_router.include_router(user_router)
    admin = config.tg_bot.admin_ids
    admin_check_router.message.filter(F.from_user.id.in_(admin))
    admin_router.include_router(admin_check_router)

