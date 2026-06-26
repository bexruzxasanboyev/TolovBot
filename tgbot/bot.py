import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage
from tgbot.config import Config, load_config
from tgbot.misc.bot_commands import set_commands
from tgbot.routes import register_all_routes



logger = logging.getLogger(__name__)


async def main():
    config: Config = load_config('.env')
    bot = Bot(token=config.tg_bot.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    storage = RedisStorage.from_url(config.redis.host) if config.tg_bot.use_redis else MemoryStorage()
    dp = Dispatcher(storage=storage)


    register_all_routes(dp, config)
    await set_commands(bot, config)



    try:
        logger.info('Starting bot')
        await bot.get_updates(offset=-1)
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await storage.close()
        await bot.session.close()
