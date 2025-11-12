import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import json

# ---------------- Настройки ----------------
TOKEN = "8368245026:AAHpoHFzlK8w7feyv5ov5zpRVad9KQMC_nQ"
ADMIN_ID = 8483280011  # Telegram ID администратора

# Загружаем прайс-лист
with open("prices.json", "r", encoding="utf-8") as f:
    PRICES = json.load(f)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ---------------- Главное меню ----------------
def main_menu():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🧱 Гипсокартон", callback_data="category:Гипсокартон"),
                InlineKeyboardButton(text="🔹 Плитка", callback_data="category:Плитка")
            ],
            [
                InlineKeyboardButton(text="🎨 Малярка", callback_data="category:Малярка"),
                InlineKeyboardButton(text="🏠 Ремонт под ключ", callback_data="category:Ремонт под ключ")
            ],
            [
                InlineKeyboardButton(text="⚙️ Другое", callback_data="category:Другое"),
                InlineKeyboardButton(text="📞 Бесплатная смета", callback_data="Смета")
            ]
        ]
    )
    return kb

# ---------------- Подменю категории ----------------
def submenu(category):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=item, callback_data=f"{category}:{item}")]
            for item in PRICES[category]
        ]
    )
    kb.inline_keyboard.append([InlineKeyboardButton(text="📋 Прайс", callback_data=f"{category}:Прайс")])
    kb.inline_keyboard.append([InlineKeyboardButton(text="🔙 Назад", callback_data="Назад")])
    return kb

# ---------------- Кнопки оставить заявку ----------------
def apply_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💬 Оставить заявку", callback_data="Заявка")],
            [InlineKeyboardButton(text="🔙 Назад", callback_data="Назад")]
        ]
    )
    return kb

# ---------------- Команда /start ----------------
@dp.message(Command(commands=["start"]))
async def cmd_start(message: types.Message):
    await message.answer("Выберите услугу:", reply_markup=main_menu())

# ---------------- Обработка callback кнопок ----------------
@dp.callback_query()
async def callbacks(call: types.CallbackQuery):
    data = call.data

    if data == "Назад":
        await call.message.edit_text("Выберите услугу:", reply_markup=main_menu())
        return

    if data == "Смета":
        await call.message.edit_text("Заполните заявку для бесплатной сметы.")
        await start_application(call.message)
        return

    if data.startswith("category:"):
        category = data.split(":", 1)[1]
        kb = submenu(category)
        await call.message.edit_text(f"Вы выбрали {category}", reply_markup=kb)
        return

    if ":" in data:
        category, item = data.split(":", 1)
        if item == "Прайс":
            msg = f"Стоимость {category}:\n"
            for k, v in PRICES[category].items():
                msg += f"• {k} — {v} лей/м²\n"
            msg += "📐 Бесплатный замер и смета."
            await call.message.edit_text(msg, reply_markup=apply_kb())
        else:
            price = PRICES[category][item]
            msg = f"{item} — {price} лей/м²\n📐 Бесплатный замер и смета."
            await call.message.edit_text(msg, reply_markup=apply_kb())
        return

    if data == "Заявка":
        await start_application(call.message)

# ---------------- Сбор заявки ----------------
futures = {}

async def wait_for_message(chat_id):
    fut = asyncio.Future()
    futures[chat_id] = fut
    result = await fut
    del futures[chat_id]
    return result

async def start_application(msg):
    chat_id = msg.chat.id
    await msg.answer("Введите ваше имя:")
    name = await wait_for_message(chat_id)

    await msg.answer("Введите телефон (или отправьте контакт):")
    phone = await wait_for_message(chat_id)

    await msg.answer("Краткое описание задачи / адрес:")
    comment = await wait_for_message(chat_id)

    text = f"📩 Новая заявка:\nИмя: {name}\nТелефон: {phone}\nКомментарий: {comment}"
    await bot.send_message(ADMIN_ID, text)
    await msg.answer("✅ Спасибо! Менеджер свяжется с вами для бесплатной сметы.")

# ---------------- Обработка текстовых сообщений ----------------
@dp.message()
async def on_message(message: types.Message):
    chat_id = message.chat.id
    if chat_id in futures:
        futures[chat_id].set_result(message.text)

# ---------------- Запуск бота ----------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    loop = asyncio.get_event_loop()
    loop.create_task(dp.start_polling(bot))
    loop.run_forever()