from enum import Enum

import pytz
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from environs import Env

env = Env()
env.read_env('.env')

TOKEN = env.str('TOKEN')
DATABASE_URL = env.str('DATABASE_URL')
BASE_URL = env.str('BASE_URL')

MSK = pytz.timezone('Europe/Moscow')

bot = Bot(token=TOKEN,
          default=DefaultBotProperties(parse_mode=ParseMode.HTML))

dp = Dispatcher(storage=MemoryStorage())

class UI(Enum):  # премиум эмодзи
    KERFUS = ('5213009700752225624', '🌟')  # керфус кипер
    URL = ('5271604874419647061', '🔗')  # ссылка
    SUCCESS = ('5206607081334906820', '✔️')  # галочка
    EVIL = ('5460947962202977310', '😾')  # злой керфус

    @property
    def id(self):
        return self.value[0]

    def __str__(self):
        return f'<tg-emoji emoji-id={self.value[0]}>{self.value[1]}</tg-emoji>'