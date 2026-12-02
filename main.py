from aiogram import Bot,Dispatcher,F 
from aiogram.types import (Message,ReplyKeyboardMarkup,KeyboardButton,InlineKeyboardMarkup,InlineKeyboardButton,CallbackQuery)
import os
from dotenv import load_dotenv
import asyncio
from database import connect,create_tables,add_vacancies,show_all_vacancii,get_vacanci,add_aplication,get_my_appl,delete_appl,get_vacancy
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext

load_dotenv()
bot = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher()
ADMIN = int(os.getenv('ADMIN_ID'))


class Addvacanci(StatesGroup):
    title = State()
    company = State()
    salary = State()


# ------------------------------------------------------
@dp.message(F.text == '/start')
async def step_one(message:Message):
    user = message.from_user
    user_menu = [
        [KeyboardButton (text = '💼 Вакансияҳо'), KeyboardButton (text = '📄 Аризаҳои ман')]
    ]

    if user.id == ADMIN:
        user_menu.append([
            KeyboardButton (text = '➕ Иловаи вакансия'),
            KeyboardButton (text = '📊 Статистика')
        ])
    butons = ReplyKeyboardMarkup(keyboard=user_menu , resize_keyboard=True)
    await message.answer(f"Хуш омадед ба боти мо @{user.username}", reply_markup=butons)
# ---------------------------------------------------------------------------------

@dp.message(F.text == '➕ Иловаи вакансия')
async def add_vacans(message:Message, state:FSMContext):
    user = message.from_user
    if user.id !=ADMIN:
        await message.answer("Ин функсия факат барои админ аст")
        return
    
    await message.answer("Номи корро ворид кунед: ")
    await state.set_state(Addvacanci.title)

@dp.message(Addvacanci.title)
async def wr_title(message:Message, state:FSMContext):
    await state.update_data(title = message.text)
    await message.answer("Номи компанияашро интихоб кун: ")
    await state.set_state(Addvacanci.company)

@dp.message(Addvacanci.company)
async def wr_company(message:Message, state:FSMContext):
    await state.update_data(company = message.text)
    await message.answer("Нархи корро равон кунед: ")
    await state.set_state(Addvacanci.salary)

@dp.message(Addvacanci.salary)
async def last_one(message:Message, state:FSMContext):
    if not message.text.isdigit():
        await message.answer("Факат ракам ворид карда метавонед!!!")
        return
    data = await state.get_data()
    res = await add_vacancies(data['title'], data['company'], int(message.text))
    if res:
        await message.answer("Вакансия иҷро шуд")
    else:
        await message.answer("Вакансия иҷро нашуд")
    await state.clear()
# ------------------------------------------------------------
@dp.message(F.text == '💼 Вакансияҳо')
async def shw_all_vac(message:Message):
    all_vac = await show_all_vacancii()
    if not all_vac:
        await message.answer("Ягон вакансии надори!!")
        return
    all_buttons = []
    for i in all_vac:
        btn = InlineKeyboardButton(
            text=f"Вакансия: {i['title']} \n Нарх:   {i['salary']} somoni",callback_data=f"vacancy:{i['id']}"
        )
        all_buttons.append([btn])
    markup = InlineKeyboardMarkup(inline_keyboard=all_buttons)
    await message.answer("Вакансияи лозимиро интихоб кунед!",reply_markup=markup)
# ----------------------------------------------------------------


class Addaplication(StatesGroup):
    full_name = State()
    phone =State()

@dp.callback_query(F.data.startswith('vacancy:'))
async def vacancy_infa(call:CallbackQuery):
    vacancy_id = int(call.data.split(':')[-1])
    vac = await get_vacanci(vacancy_id)

    buttons = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton (text = '✅ Ариза додан', callback_data=f"apply:{vac['id']}")]
        ]
    )
    await call.message.answer(
        f"💼 Вазифа: {vac['title']}\n"
        f"🏢 Ширкат: {vac['company']}\n"
        f"💰 Маош: {vac['salary']} см",
        reply_markup=buttons
    )
    await call.answer()

@dp.callback_query(F.data.startswith('apply:'))
async def start_apply(call:CallbackQuery, state:FSMContext):
    vacanci_id = int(call.data.split(':')[-1])
    await state.update_data(vacanci_id=vacanci_id)
    await call.message.answer("Ному насабатонро нависед: ")
    await state.set_state(Addaplication.full_name)
    await call.answer()


@dp.message(Addaplication.full_name)
async def get_full_name(message:Message, state:FSMContext):
    await state.update_data(full_name = message.text)
    await message.answer("Номери телефонатонро равон кунед")
    await state.set_state(Addaplication.phone)


@dp.message(Addaplication.phone)
async def get_number(message:Message, state:FSMContext):
    data = await state.get_data()
    res = await add_aplication(
        message.from_user.id,
        data ['vacanci_id'],
        data ['full_name'],
        message.text
    )
    if res:
        await message.answer("✅ Аризаи Шумо фиристода шуд!")
    else:
        await message.answer("❌ Аризаи Шумо фиристода нашуд!")
    await state.clear()
# --------------------------------------------------------------------------

@dp.message(F.text == '📄 Аризаҳои ман')
async def get_my_aappl(message:Message):
    user =message.from_user
    appl = await get_my_appl(user.id) 
    if not appl:
        await message.answer("❌ Шумо ягон ариза надоред")
        return
    for i in appl:
        button = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton (text='❌ Бекор кардан',callback_data=f"cancel:{i['id']}")]

            ]
        )
        await message.answer(
            f'Name: {i['title']}\n'
            f'Company: {i['company']}\n'
            f'Salary: {i['salary']}\n'
            f'Full_name: {i['full_name']}\n'
            f'phone: {i['phone']}',
            reply_markup=button   
        )
@dp.callback_query(F.data.startswith('cancel:'))
async def canel(call:CallbackQuery):
    id_app = int(call.data.split(':')[-1])
    result = await delete_appl(id_app)
    if result:
        await call.message.answer("✅ Аризаи шумо бекор карда шуд") 
    else:
        await call.message.answer("Аризаи шумо бекор карда нашуд тафтиш намоед") 
    await call.answer()
# -----------------------------------------------------

@dp.message(F.text == '📊 Статистика')
async def stats_menu(message: Message):
    all_vac = await show_all_vacancii()
    if not all_vac:
        await message.answer("Ҳоло ягон вакансия нест!")
        return

    btns = []
    for i in all_vac:
        btn = InlineKeyboardButton(text=i['title'], callback_data=f"static:{i['id']}")
        btns.append([btn])
    await message.answer("Вакансияро интихоб кунед:", reply_markup=InlineKeyboardMarkup(inline_keyboard=btns))


@dp.callback_query(F.data.startswith('static:'))
async def show_stat_info(call: CallbackQuery):
    vac_id = int(call.data.split(':')[-1])
    users = await get_vacancy(vac_id)

    text = f"Интихоб карданд: {len(users)} нафар\n\n"
    for i in users:
        text += f"{i['full_name']} - {i['phone']}\n"

    await call.message.answer(text)
    await call.answer()


















async def main():
    print("Bot started!!")
    await connect()
    await create_tables()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())