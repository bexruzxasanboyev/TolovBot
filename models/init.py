import os

from tortoise import Tortoise

from tgbot.config import Config, load_config

config: Config = load_config('.env')
database = config.database


async def init():
     await Tortoise.init(
         db_url=f'postgres://{database.user}:{database.password}@{database.host}:5432/{database.database}',
         modules={'models': ['models.models']},
         timezone="Asia/Tashkent",
     )

     await Tortoise.generate_schemas()
     conn = Tortoise.get_connection("default")
     await conn.execute_query("SET TIMEZONE='Asia/Tashkent';")

     await Tortoise.generate_schemas()

# BASE_DIR = os.path.dirname(os.path.realpath(__file__))
#
#
# async def init():
#     await Tortoise.init(
#         db_url='sqlite:///'+os.path.join(BASE_DIR,'base.db?check_same_thread=False'),
#         modules={'models': ['models.models']},
#         use_tz=True,
#         timezone="Asia/Tashkent"
#     )
#
#     await Tortoise.generate_schemas()
