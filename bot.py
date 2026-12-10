import secret
import random
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import json

bot = Bot(token=secret.TOKEN)
dp = Dispatcher()

class AddActivity(StatesGroup):
    photo = State()
    caption = State()

class Mailing(StatesGroup):
    photo = State()
    caption = State()

def main_keyboard(user_id):
    buttons = [
        [KeyboardButton(text="Карта дня")]
    ]
    if user_id == secret.admin:
        buttons.append([KeyboardButton(text="Добавить активность"), KeyboardButton(text="Все активности"),KeyboardButton(text="Рассылка")])


    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


card_buttons = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Другая карта", callback_data="new_card")],
    [InlineKeyboardButton(text="Выполнено", callback_data="done")],
    [InlineKeyboardButton(text='Удалить', callback_data='delete')]])

def save_user(user_id: int):
    try:
        with open("users.txt", "r", encoding="utf-8") as f:
            users = f.read().splitlines()
    except FileNotFoundError:
        users = []

    if str(user_id) not in users:
        with open("users.txt", "a", encoding="utf-8") as f:
            f.write(str(user_id) + "\n")


@dp.message(Command("start"))
async def cmd_start(message: Message):
    save_user(message.from_user.id)
    await message.answer(
        f"Привет, {message.from_user.first_name}! Это бот «Активность дня». Жми кнопку!",
        reply_markup=main_keyboard(message.from_user.id))


def load_activities():
    try:
        with open("activities.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_activities(activities):
    with open("activities.json", "w", encoding="utf-8") as file:
        json.dump(activities, file, ensure_ascii=False, indent=4)


@dp.message(F.text == "Карта дня")
async def day_card(message: Message):
    caption, photo_id = random.choice(list(load_activities().items()))
    await message.answer_photo(photo_id, caption=caption, reply_markup=card_buttons)


@dp.callback_query(F.data == "new_card")
async def new_card(callback: CallbackQuery):
    await callback.message.delete()
    caption, photo_id = random.choice(list(load_activities().items()))
    await callback.message.answer_photo(photo_id, caption=caption, reply_markup=card_buttons)
    await callback.answer()


@dp.callback_query(F.data == "done")
async def card_done(callback: CallbackQuery):
    praises = ["Молодец, так держать!",
               "Ты большая умница!",
               "Горжусь тобой! Отличная работа!"]
    await callback.message.answer(random.choice(praises))
    await callback.answer()


@dp.message(F.text == "Добавить активность", F.from_user.id == secret.admin)
async def add_start(message: Message, state: FSMContext):
    await state.set_state(AddActivity.photo)
    await message.answer("Пришли картинку для новой активности")


@dp.message(AddActivity.photo, F.photo)
async def add_photo(message: Message, state: FSMContext):
    await state.update_data(photo=message.photo[-1].file_id)
    await state.set_state(AddActivity.caption)
    await message.answer("Картинка сохранена. Теперь пришли текст активности")


@dp.message(AddActivity.caption, F.text)
async def add_caption(message: Message, state: FSMContext):
    data = await state.get_data()
    activities = load_activities()
    activities[message.text] = data["photo"]
    save_activities(activities)
    await state.clear()
    await message.answer("Новая активность добавлена!")

@dp.message(F.text == "Все активности", F.from_user.id == secret.admin)
async def all_activities(message: Message):
    activities = load_activities()
    text = "\n".join(
        f"{number}. {caption}"
        for number, caption in enumerate(activities, start=1)
    )
    await message.answer("Все активности:\n" + text)


@dp.message(F.text == "Рассылка", F.from_user.id == secret.admin)
async def mailing_start(message: Message, state: FSMContext):
    await state.set_state(Mailing.photo)
    await message.answer("Пришли фото для рассылки")


@dp.message(Mailing.photo, F.photo)
async def mailing_photo(message: Message, state: FSMContext):
    await state.update_data(photo=message.photo[-1].file_id)
    await state.set_state(Mailing.caption)
    await message.answer("Теперь пришли текст рассылки")


@dp.message(Mailing.caption, F.text)
async def mailing_text(message: Message, state: FSMContext):
    data = await state.get_data()
    with open("users_id.txt", "r", encoding="utf-8") as file:
        users = file.read().split()
    for user_id in users:
        await bot.send_photo(int(user_id), data["photo"], caption=message.text)
    await state.clear()
    await message.answer(f"Рассылка ушла {len(users)} пользователям!")


from aiohttp import web
import os

async def handle(request):
    return web.Response(text="Bot is running")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

# --- Немного меняем запуск, чтобы работал и сайт, и бот ---
async def main():
    print("Бот запущен!")
    # Запускаем сайт-заглушку в фоне
    asyncio.create_task(start_web_server()) 
    # Запускаем самого бота
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
