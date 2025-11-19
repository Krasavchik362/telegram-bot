from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import Command
import asyncio

TOKEN = "8218231415:AAHNkmvfnpfqQwNpp6xIfX4lq3shn9UaKP4"

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# --- збереження повідомлень та історії меню ---
user_last_message = {}
user_menu_history = {}

# --- Головний вступ ---
INTRO_TEXT = (
    "🇷🇺 <b>Поддержка защитников Отечества — в одном месте!</b>\n\n"
    "Наш бот объединяет важнейшие онлайн-сервисы для военнослужащих и их семей:\n\n"
    "💰 <b>Минобороны РФ</b>\n❤️ <b>Забота о здоровье</b>\n⚖️ <b>Юридическая помощь</b>\n"
    "🎖️ <b>Программы лояльности</b>\n\n"
    "📲 Всё официально, безопасно и удобно прямо в Telegram."
)


def create_main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="🏛 Минобороны РФ", callback_data="menu_auto")
    kb.button(text="❤️ Забота о здоровье", callback_data="menu_health")
    kb.button(text="⚖️ Юридическая помощь", callback_data="menu_law")
    kb.button(text="🎖️ Программы лояльности", callback_data="menu_support")
    kb.adjust(1)
    return kb.as_markup()


async def show_main_menu(user_id: int):
    user_menu_history[user_id] = []

    if user_id in user_last_message:
        try:
            await user_last_message[user_id].edit_text(INTRO_TEXT, reply_markup=create_main_menu())
            return
        except Exception:
            pass
    msg = await bot.send_message(chat_id=user_id, text=INTRO_TEXT, reply_markup=create_main_menu())
    user_last_message[user_id] = msg


@dp.message(Command("start"))
async def start(message: types.Message):
    await show_main_menu(message.from_user.id)


@dp.message(Command("help"))
async def help_command(message: types.Message):
    help_text = (
        "ℹ️ <b>Помощь</b>\n\n"
        "Этот бот помогает военнослужащим и их семьям получать доступ к важным сервисам:\n\n"
        "🏛 <b>Минобороны РФ</b>\n❤️ <b>Здоровье</b>\n⚖️ <b>Юридическая помощь</b>\n"
        "🎖️ <b>Программы лояльности</b>\n\n"
        "Используйте кнопки в меню для навигации."
    )

    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ В главное меню", callback_data="back_main")
    kb.adjust(1)
    await message.answer(help_text, reply_markup=kb.as_markup())


@dp.message(Command("support"))
async def support_command(message: types.Message):
    text = (
        "🆘 <b>Служба поддержки</b>\n\n"
        "Если у вас возникли вопросы, проблемы с работой бота или нужна помощь — "
        "вы можете связаться с поддержкой по ссылке ниже."
    )

    kb = InlineKeyboardBuilder()
    kb.button(text="🔗 Связаться с поддержкой", url="https://telegr.click/auth/MGQ3MTM3Y")
    kb.button(text="⬅️ В главное меню", callback_data="back_main")
    kb.adjust(1)
    await message.answer(text, reply_markup=kb.as_markup())


# --- універсальна функція для підменю ---
async def show_section(callback: types.CallbackQuery, description: str, buttons: list[tuple[str, str]]):
    kb = InlineKeyboardBuilder()
    for text, cb in buttons:
        kb.button(text=text, callback_data=cb)
    kb.button(text="⬅️ Назад", callback_data="back_step")
    kb.adjust(1)

    history = user_menu_history.get(callback.from_user.id, [])
    history.append((description, buttons))
    user_menu_history[callback.from_user.id] = history

    await callback.answer()
    msg = await callback.message.edit_text(description, reply_markup=kb.as_markup())
    user_last_message[callback.from_user.id] = msg


# --- головні категорії ---
@dp.callback_query(lambda c: c.data == "menu_auto")
async def menu_auto(callback: types.CallbackQuery):
    description = (
        "🏛 <b>Минобороны РФ</b>\n\n"
        "Проверяйте выплаты, получайте справки и новости.\n\nВыберите нужный раздел 👇"
    )
    await show_section(callback, description, [
        ("💰 Личный кабинет", "info_auto_1"),
        ("📄 Финансовая информация", "info_auto_2"),
    ])


@dp.callback_query(lambda c: c.data == "menu_health")
async def menu_health(callback: types.CallbackQuery):
    description = (
        "❤️ <b>Забота о здоровье</b>\n\n"
        "Программы диагностики и реабилитации для участников СВО.\n\nВыберите направление 👇"
    )
    await show_section(callback, description, [
        ("🫀 Кардиология", "info_health_1"),
        ("💆 Реабилитация", "info_health_2"),
    ])


@dp.callback_query(lambda c: c.data == "menu_law")
async def menu_law(callback: types.CallbackQuery):
    description = (
        "⚖️ <b>Юридическая помощь</b>\n\n"
        "Консультации и оформление обращений.\n\nВыберите опцию 👇"
    )
    await show_section(callback, description, [
        ("📘 Консультация юриста", "info_law_1"),
        ("📄 Подать обращение", "info_law_2"),
    ])


# --- Программы лояльности ---
@dp.callback_query(lambda c: c.data == "menu_support")
async def menu_support(callback: types.CallbackQuery):
    description = (
        "🎖️ <b>Программы лояльности</b>\n\n"
        "Специальные предложения для военнослужащих.\n\nВыберите вариант 👇"
    )
    await show_section(callback, description, [
        ("🛒 Воєнторг", "info_loyalty_warshop"),
        ("🏦 ЦБ РФ", "info_loyalty_bank"),
        ("⛽ Лукойл", "info_loyalty_lukoil"),
    ])


# --- Воєнторг ---
@dp.callback_query(lambda c: c.data == "info_loyalty_warshop")
async def info_loyalty_warshop(callback: types.CallbackQuery):
    description = (
        "🛒 <b>Воєнторг</b>\n\n"
        "Скидки и специальные предложения для военнослужащих по военному билету.\n\nВыберите опцию 👇"
    )
    await show_section(callback, description, [
        ("🎫 Скидки по военному билету", "info_support_1"),
        ("💵 Специальные предложения", "info_support_2"),
    ])


# --- ЦБ РФ ---
@dp.callback_query(lambda c: c.data == "info_loyalty_bank")
async def info_loyalty_bank(callback: types.CallbackQuery):
    description = (
        "🏦 <b>Центральный банк РФ</b>\n\n"
        "Сниженная ставка по ипотеке участникам и ветеранам боевых действий.\n"
        "Обнуление кредитной истории в федеральном реестре участников СВО.\n\nВыберите опцию 👇"
    )
    await show_section(callback, description, [
        ("🏠 Ипотека и ставки", "info_bank_1"),
        ("📑 Кредитная история", "info_bank_2"),
    ])


# --- Лукойл ---
@dp.callback_query(lambda c: c.data == "info_loyalty_lukoil")
async def info_loyalty_lukoil(callback: types.CallbackQuery):
    description = (
        "⛽ <b>Лукойл</b>\n\n"
        "Специальная карта 'Защитник'.\nОбслуживание без очереди.\nВыездная помощь при поломке или пустом баке.\n\nВыберите опцию 👇"
    )
    await show_section(callback, description, [
        ("🔹 Спецкарта", "info_lukoil_1"),
        ("🛠️ Выездная помощь", "info_lukoil_2"),
    ])


# --- інформаційні вікна з посиланням ---
async def show_info(callback: types.CallbackQuery, text: str, url: str):
    kb = InlineKeyboardBuilder()
    kb.button(text="🔗 Перейти к каналу", url=url)
    kb.button(text="⬅️ Назад", callback_data="back_step")
    kb.adjust(1)

    history = user_menu_history.get(callback.from_user.id, [])
    history.append((text, []))
    user_menu_history[callback.from_user.id] = history

    await callback.answer()
    msg = await callback.message.edit_text(text, reply_markup=kb.as_markup())
    user_last_message[callback.from_user.id] = msg


# --- окремі пункти ---
@dp.callback_query(lambda c: c.data == "info_auto_1")
async def info_auto_1(callback: types.CallbackQuery):
    await show_info(callback,
        "💰 <b>Личный кабинет Минобороны РФ</b>\n\nПроверяйте начисления и новости.",
        "https://t.me/+kvaPyAdvaT1kMjgy")


@dp.callback_query(lambda c: c.data == "info_auto_2")
async def info_auto_2(callback: types.CallbackQuery):
    await show_info(callback,
        "📄 <b>Финансовая информация</b>\n\nВсе актуальные данные о выплатах и компенсациях.",
        "https://t.me/+kvaPyAdvaT1kMjgy")


@dp.callback_query(lambda c: c.data == "info_health_1")
async def info_health_1(callback: types.CallbackQuery):
    await show_info(callback,
        "🫀 <b>Кардиологическая программа</b>\n\nПолное обследование со скидкой 50%.",
        "https://t.me/+f0VplWgSmeEzOWQy")


@dp.callback_query(lambda c: c.data == "info_health_2")
async def info_health_2(callback: types.CallbackQuery):
    await show_info(callback,
        "💆 <b>Реабилитация</b>\n\nФизиотерапия, психологическая поддержка и программы для бойцов.",
        "https://t.me/+f0VplWgSmeEzOWQy")


@dp.callback_query(lambda c: c.data == "info_law_1")
async def info_law_1(callback: types.CallbackQuery):
    await show_info(callback,
        "⚖️ <b>Юридическая консультация</b>\n\nБесплатная помощь юристов.",
        "https://t.me/+DShJsJXkJE1lMzZi")


@dp.callback_query(lambda c: c.data == "info_law_2")
async def info_law_2(callback: types.CallbackQuery):
    await show_info(callback,
        "📄 <b>Подать обращение</b>\n\nОтправьте запрос и получите ответ юриста.",
        "https://t.me/+DShJsJXkJE1lMzZi")


@dp.callback_query(lambda c: c.data == "info_support_1")
async def info_support_1(callback: types.CallbackQuery):
    await show_info(callback,
        "🎫 <b>Скидки по военному билету</b>\n\nПрограмма лояльности для защитников.",
        "https://t.me/+OQVnnT2pNhU3ZDM6")


@dp.callback_query(lambda c: c.data == "info_support_2")
async def info_support_2(callback: types.CallbackQuery):
    await show_info(callback,
        "💵 <b>Специальные предложения</b>\n\nЛучшие акции и льготы для участников СВО.",
        "https://t.me/+OQVnnT2pNhU3ZDM6")


# --- ЦБ РФ підменю ---
@dp.callback_query(lambda c: c.data == "info_bank_1")
async def info_bank_1(callback: types.CallbackQuery):
    await show_info(callback,
        "🏠 <b>Ипотека и ставки</b>\n\nСниженная ставка по ипотеке участникам и ветеранам боевых действий.",
        "https://t.me/+UVYsdZMZ1h1kODYy")


@dp.callback_query(lambda c: c.data == "info_bank_2")
async def info_bank_2(callback: types.CallbackQuery):
    await show_info(callback,
        "📑 <b>Кредитная история</b>\n\nОбнуление кредитной истории в федеральном реестре участников СВО.",
        "https://t.me/+UVYsdZMZ1h1kODYy")


# --- Лукойл підменю ---
@dp.callback_query(lambda c: c.data == "info_lukoil_1")
async def info_lukoil_1(callback: types.CallbackQuery):
    await show_info(callback,
        "🔹 <b>Специальная карта 'Защитник'</b>\nОбслуживание без очереди.",
        "https://t.me/+ZzhLZtZMtPJkZDE6")


@dp.callback_query(lambda c: c.data == "info_lukoil_2")
async def info_lukoil_2(callback: types.CallbackQuery):
    await show_info(callback,
        "🛠️ <b>Выездная помощь</b>\nПомощь при поломке автомобиля или пустом баке.",
        "https://t.me/+ZzhLZtZMtPJkZDE6")


# --- кнопки назад ---
@dp.callback_query(lambda c: c.data == "back_step")
async def back_step(callback: types.CallbackQuery):
    history = user_menu_history.get(callback.from_user.id, [])
    if len(history) > 1:
        history.pop()
        prev_description, prev_buttons = history[-1]
        user_menu_history[callback.from_user.id] = history

        kb = InlineKeyboardBuilder()
        for text, cb in prev_buttons:
            kb.button(text=text, callback_data=cb)
        kb.button(text="⬅️ Назад", callback_data="back_step")
        kb.adjust(1)

        await callback.answer()
        msg = await callback.message.edit_text(prev_description, reply_markup=kb.as_markup())
        user_last_message[callback.from_user.id] = msg
    else:
        await show_main_menu(callback.from_user.id)


@dp.callback_query(lambda c: c.data == "back_main")
async def back_main(callback: types.CallbackQuery):
    await show_main_menu(callback.from_user.id)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
