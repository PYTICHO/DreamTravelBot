import os, logging, asyncio, sys, time
from os import getenv
from aiogram import Bot, Dispatcher, types, html, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import *
from aiogram.filters import *
from dotenv import load_dotenv
from texts import *

from db import init_db
from db_services import get_user, add_user

load_dotenv()

# Main data
TG_BOT_TOKEN = os.getenv('TG_BOT_TOKEN')
bot = Bot(token=TG_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s]: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8")
    ]
)



# -------------------------------------- Start ----------------------------------------

@dp.startup()
async def on_startup():
    await init_db()
    logging.info("✅ БД инициализирована при запуске бота")

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    telegram_id = message.from_user.id
    username = message.from_user.username
    full_name = message.from_user.full_name
    # Создаем кнопку Начала Путешествия
    inline_markup = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Начать путешествие", callback_data="callback_travel")]
        ]
    )

    user = await get_user(telegram_id=message.from_user.id)
    # Если пользователя нет:
    if user == None:
        # Добавляем нового пользователя и приветствуем его
        await add_user(telegram_id, username)
        return message.answer(get_welcome_new_user_html(full_name), reply_markup=inline_markup)
    
    # Если пользователь есть:
    return message.answer(get_welcome_new_user_html(full_name), reply_markup=inline_markup)

# Обрабатывает кнопку Начать путешествие у новых пользователей
@dp.callback_query(F.data == "callback_travel")
async def callback_travel(callback: types.CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)
    await cmd_travel(callback.message)  # вызываем /travel вручную




# ------------------------------------- Travel --------------------------------------

#Путешествие
@dp.message(Command("travel"))
async def cmd_travel(message: types.Message):
    await message.answer("Ты стоишь на развилке между двумя дорогами...")








# ------------------------------------ Init ------------------------------------------
# Инициализация и запуск
async def main() -> None:
    await dp.start_polling(bot)

if __name__=="__main__":
    logging.info("Бот запущен ✅")
    asyncio.run(main())