
import asyncio
import logging

from tortoise import run_async

from logs.logger_conf import setup_logging
from models import init
from tgbot.bot import main

logger = logging.getLogger()

run_async(init.init())

if __name__ == '__main__':
    try:
        setup_logging('logs/logger.yml')
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.error("Bot stopped!")
