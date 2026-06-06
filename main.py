import asyncio
import json
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID", "")
MANAGER_USERNAME = os.getenv("MANAGER_USERNAME", "One_1_to_1_One")

if not BOT_TOKEN or ":" not in BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing or invalid")

ADMIN_ID_INT = int(ADMIN_ID) if ADMIN_ID and ADMIN_ID.isdigit() else None

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
PRODUCTS_PATH = Path("data/products.json")


def load_products():
    if not PRODUCTS_PATH.exists():
        return []
    with open(PRODUCTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="🔥 Акции", callback_data="sales")],
        [InlineKeyboardButton(text="📦 Доставка и оплата", callback_data="delivery")],
        [InlineKeyboardButton(text="👤 Менеджер", url=f"https://t.me/{MANAGER_USERNAME}")],
    ])


def back_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="start")]
    ])


def categories_menu():
    products = load_products()
    categories = sorted(set(p["category"] for p in products))
    keyboard = [[InlineKeyboardButton(text=category, callback_data=f"cat:{category}")] for category in categories]
    keyboard.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="start")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def products_menu(category):
    products = [p for p in load_products() if p["category"] == category]
    keyboard = [[InlineKeyboardButton(text=p["name"], callback_data=f"product:{p['id']}")] for p in products]
    keyboard.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="catalog")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def product_keyboard(product_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Оформить заказ", callback_data=f"order:{product_id}")],
        [InlineKeyboardButton(text="💬 Написать менеджеру", url=f"https://t.me/{MANAGER_USERNAME}")],
        [InlineKeyboardButton(text="⬅️ Назад в каталог", callback_data="catalog")],
    ])


async def show_start(message_or_call):
    text = (
        "👋 Добро пожаловать в ONE TO 1\n\n"
        "🛍 Магазин одежды и аксессуаров.\n\n"
        "Выберите раздел ниже 👇"
    )
    if isinstance(message_or_call, Message):
        await message_or_call.answer(text, reply_markup=main_menu())
    else:
        await message_or_call.message.edit_text(text, reply_markup=main_menu())


@dp.message(CommandStart())
async def start(message: Message):
    await show_start(message)


@dp.callback_query(F.data == "start")
async def start_callback(call: CallbackQuery):
    await call.answer()
    await show_start(call)


@dp.callback_query(F.data == "catalog")
async def catalog(call: CallbackQuery):
    await call.answer()
    await call.message.edit_text("🛍 Каталог ONE TO 1\n\nВыберите категорию:", reply_markup=categories_menu())


@dp.callback_query(F.data.startswith("cat:"))
async def category(call: CallbackQuery):
    await call.answer()
    category_name = call.data.split("cat:", 1)[1]
    await call.message.edit_text(f"{category_name}\n\nВыберите товар:", reply_markup=products_menu(category_name))


@dp.callback_query(F.data.startswith("product:"))
async def product(call: CallbackQuery):
    await call.answer()
    product_id = call.data.split("product:", 1)[1]
    product = next((p for p in load_products() if p["id"] == product_id), None)
    if not product:
        await call.message.edit_text("Товар не найден.", reply_markup=back_menu())
        return

    sizes = " / ".join(product.get("sizes", []))
    text = (
        f"🛍 {product['name']}\n\n"
        f"💶 Цена: {product['price']}\n"
        f"📏 Размеры: {sizes}\n"
        f"📦 Наличие: в наличии\n\n"
        f"{product.get('description', '')}\n\n"
        "Для заказа нажмите кнопку ниже 👇"
    )
    await call.message.edit_text(text, reply_markup=product_keyboard(product_id))


@dp.callback_query(F.data.startswith("order:"))
async def order(call: CallbackQuery):
    await call.answer()
    product_id = call.data.split("order:", 1)[1]
    product = next((p for p in load_products() if p["id"] == product_id), None)
    if not product:
        await call.message.edit_text("Товар не найден.", reply_markup=back_menu())
        return

    user = call.from_user
    username = f"@{user.username}" if user.username else "username скрыт"

    await call.message.edit_text(
        "✅ Заявка создана!\n\n"
        f"Товар: {product['name']}\n\n"
        "Менеджер скоро свяжется с вами.\n"
        f"Или напишите сразу: @{MANAGER_USERNAME}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Написать менеджеру", url=f"https://t.me/{MANAGER_USERNAME}")],
            [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="start")]
        ])
    )

    if ADMIN_ID_INT:
        admin_text = (
            "🔔 Новый заказ ONE TO 1\n\n"
            f"🛍 Товар: {product['name']}\n"
            f"💶 Цена: {product['price']}\n"
            f"👤 Клиент: {user.full_name}\n"
            f"📲 Telegram: {username}\n"
            f"🆔 ID: {user.id}"
        )
        await bot.send_message(ADMIN_ID_INT, admin_text)


@dp.callback_query(F.data == "sales")
async def sales(call: CallbackQuery):
    await call.answer()
    await call.message.edit_text(
        "🔥 Акции ONE TO 1\n\nСейчас актуальные предложения появятся здесь.\n\nСледите за обновлениями 👀",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "delivery")
async def delivery(call: CallbackQuery):
    await call.answer()
    await call.message.edit_text(
        "📦 Доставка и оплата\n\n"
        "🚚 Доставка по Франции и странам ЕС.\n"
        "💳 Оплата обсуждается с менеджером.\n"
        "⏱ Сроки доставки зависят от города.\n\n"
        "Для уточнения деталей напишите менеджеру.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Написать менеджеру", url=f"https://t.me/{MANAGER_USERNAME}")],
            [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="start")]
        ])
    )


async def main():
    print("ONE TO 1 bot started...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
