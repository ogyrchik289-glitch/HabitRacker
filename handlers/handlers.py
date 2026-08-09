import asyncio
from datetime import datetime
from aiogram import Router, Bot
from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext  
from aiogram.filters import StateFilter
from keyboards.menu_kb import menu_keyboard, statistic_keyboard, build_habit_keyboard, build_habit_done, notifications_kb, build_notifications_keyboard
from db.models import HabitRepository
from utils.streak import calculate_streak
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from handlers.stats import get_data, build_weekly_chart, build_line_chart, get_data_from_date
from aiogram.types import BufferedInputFile
import aiosqlite
from handlers.quotes import get_motivation_quote

handler_router = Router()

class Registration(StatesGroup):
    waiting_name = State()
    waiting_for_time = State()
    
    
@handler_router.message(Command("start"))
async def start_menu(message: Message, repo: HabitRepository):
    await repo.get_or_create_user(message.from_user.id)
    await message.answer(f"""Привет, {message.from_user.full_name}! 👋

Я — твой персональный трекер привычек, и моя задача простая: помочь тебе не потерять дисциплину, даже когда мотивация решит взять отгул.

Каждый день, который ты отмечаешь — кирпичик в стену твоей новой рутины. А я буду считать твой стрик 🔥, показывать прогресс графиками и мягко напоминать, что "завтра" — не лучший день для старта, лучший — сегодня.

Хочешь прогрессировать и держать дисциплину? Жми на кнопку и добавляй первую привычку 👇""", reply_markup=menu_keyboard)
    
@handler_router.message(Command("menu"))    
async def show_menu(message: Message):
    await message.answer("Меню Бота:", reply_markup=menu_keyboard)
    
@handler_router.message(Command("help"))
async def command_list(message: Message):
    await message.answer(""" Вот доступный список команд 👇
        /start - запуск бота
        /menu - вывести меню
        /statistic - меню статистики
        /notifications - настроить уведомления""")

@handler_router.callback_query(F.data == "add_habit")
async def start_adding(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await state.set_state(Registration.waiting_name)
    await callback_query.message.answer("Введите название привычки: ")
    
@handler_router.message(StateFilter(Registration.waiting_name))
async def finish_adding(message: Message, state: FSMContext, repo: HabitRepository):
    name = message.text
    user = await repo.get_or_create_user(message.from_user.id)
    await repo.add_habit(user_id=user["id"], name=name, habit_type="daily", status="active")
    await message.answer("Привычка успешно добавлена! Вы можете увидеть её в списке вашей привычек")
    await state.clear()
    
@handler_router.callback_query(F.data == "list_habits")
async def list_habits(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    user = await repo.get_or_create_user(tg_id=callback_query.from_user.id)
    habits = await repo.get_user_habits(user_id=user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек. Чтобы добавить открой меню и нажми на кнопку: Добавить привычку📋📝")
        return
    for habit in habits:
        await callback_query.message.answer(habit["name"], reply_markup=build_habit_keyboard(habit["id"]))
        
@handler_router.callback_query(F.data.startswith("done_"))
async def mark_h_done(callback_query: CallbackQuery, repo: HabitRepository):
    habit_id = int(callback_query.data.split("_")[1])
    today = datetime.date.today().isoformat()
    success = await repo.mark_habit_done(habit_id, today)
    if success:
        await callback_query.message.edit_reply_markup(reply_markup=build_habit_done(habit_id))
        await callback_query.answer("Вы успешно отметили привычку выполненой!")
    else:
        await callback_query.answer("Привычка уже отмечена выполненой на сегодня!")
        
        
@handler_router.callback_query(F.data.startswith("delete_"))
async def delete_habit_handler(callback_query: CallbackQuery, repo: HabitRepository):
    habit_id = int(callback_query.data.split("_")[1])
    await repo.delete_habit(habit_id)
    await callback_query.message.delete()
    await callback_query.answer("Привычка успешно удалена!")
    
@handler_router.message(Command("statistic"))
async def statistic_handler(message: Message):
    await message.answer("Выберите пункт: ", reply_markup=statistic_keyboard)
    
@handler_router.callback_query(F.data == "streak")
async def show_streak(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    user = await repo.get_or_create_user(callback_query.from_user.id)
    habits = await repo.get_user_habits(user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек")
        return
    today = datetime.date.today().isoformat()
    lines = []
    for habit in habits:
        logs = await repo.get_habit_logs(habit["id"], habit["created_at"], today)
        dates = [row["date"] for row in logs]
        streak = calculate_streak(dates)
        lines.append(f"{habit['name']}: 🔥 {streak} дней подряд")

    text = "\n".join(lines)
    await callback_query.message.answer(text)
    
@handler_router.callback_query(F.data == "weekly")
async def show_weekly_stats(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    await callback_query.message.answer("Пожалуйста подождите. Это может занять некоторое время...")
    user = await repo.get_or_create_user(callback_query.from_user.id)
    habits = await repo.get_user_habits(user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек. Статистика пуста")
        return
    data = await get_data(habits, repo, 7)
    buf = build_weekly_chart(data)
    photo = BufferedInputFile(buf.read(), filename="weekly.png") 
    await callback_query.message.answer_photo(photo)       

@handler_router.callback_query(F.data == "monthly")
async def show_monthly_stats(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    await callback_query.message.answer("Пожалуйста подождите. Это может занять некоторое время...")
    user = await repo.get_or_create_user(callback_query.from_user.id)
    habits = await repo.get_user_habits(user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек. Статистика пуста")
        return
    data = await get_data(habits, repo, 30)
    buf = build_line_chart(data, "Продуктивность за месяц")
    photo = BufferedInputFile(buf.read(), filename="monthly.png")
    await callback_query.message.answer_photo(photo)
    
@handler_router.callback_query(F.data == "daily")
async def show_daily_stats(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    await callback_query.message.answer("Пожалуйста подождите. Это может занять некоторое время...")
    user = await repo.get_or_create_user(callback_query.from_user.id)
    habits = await repo.get_user_habits(user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек. Статистика пуста")   
        return
    completed = 0
    lines = []
    today = datetime.date.today().isoformat()
    for habit in habits:
        done = await repo.is_done_today(habit["id"], today)
        mark = "✅" if done else "⬜"
        lines.append(f"{mark} {habit['name']}")
        if done:
            completed += 1
            
    percent = (completed / len(habits)) * 100
    header = f"Сегодня выполнено {completed} из {len(habits)} ({percent:.0f}%)\n\n"
    text = header + "\n".join(lines)
    await callback_query.message.answer(text)
    
@handler_router.callback_query(F.data == "total")
async def show_total_stats(callback_query: CallbackQuery, repo: HabitRepository):
    await callback_query.answer()
    await callback_query.message.answer("Пожалуйста подождите. Это может занять некоторое время...")
    user = await repo.get_or_create_user(callback_query.from_user.id)
    habits = await repo.get_user_habits(user["id"])
    if not habits:
        await callback_query.message.answer("У вас ещё нет привычек. Статистика пуста")
        return

    earliest_date = min(habit["created_at"] for habit in habits)
    data = await get_data_from_date(habits, repo, earliest_date)
    buf = build_line_chart(data, "Продуктивность за всё время")
    photo = BufferedInputFile(buf.read(), filename="total.png")
    await callback_query.message.answer_photo(photo)

@handler_router.message(Command("notifications"))
async def notifications_menu(message: Message):
    await message.answer("""Меню уведомлений📣:
Здесь ты можешь добавить уведомления чтобы не забыввать о своих привычках!
А также посмотреть все активные уведомления, или же удалить то которое уже не нужно""", reply_markup=notifications_kb)

@handler_router.callback_query(F.data == "list_not")
async def show_notifications(callback_query: CallbackQuery, repo: HabitRepository):
    user = await repo.get_or_create_user(callback_query.from_user.id)
    notes = await repo.get_notifications(user["id"])
    if not notes:
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="notify_menu"))
        
        await callback_query.message.edit_text("У вас ещё нет активных уведомлений 📭", reply_markup=builder.as_markup())
        return
    
    text = generate_text(notes)
    
    kb = build_notifications_keyboard(notes)
    
    await callback_query.message.edit_text(
        text, 
        reply_markup=kb,
        parse_mode="Markdown"
    )

def generate_text(notes: list):
    if not notes:
        return "У вас ещё нет активных уведомлений 📭"
    
    text = "📋 *Твои активные напоминания:*\n\n"
    for i, note in enumerate(notes, start=1):
        text += f"ID.{i} - ⏰ {note['hour']:02}:{note['minute']:02}\n"
            
    text += "\n*Нажми на время ниже, чтобы удалить напоминание:*"
    return text
    

@handler_router.callback_query(F.data.startswith("delnote_"))
async def delete_notification(callback_query: CallbackQuery, repo:HabitRepository):
    not_id = int(callback_query.data.split("_")[1])
    await repo.delete_notification(not_id)
    await callback_query.answer("Напоминание успешно удалено!")
    
    user = await repo.get_or_create_user(callback_query.from_user.id)
    notes = await repo.get_notifications(user["id"])
    
    if not notes:
            builder = InlineKeyboardBuilder()
            builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="notify_menu"))
            await callback_query.message.edit_text("У вас ещё нет активных уведомлений 📭", reply_markup=builder.as_markup())
            return
    else:
        text = generate_text(notes)
        kb = build_notifications_keyboard(notes)
        await callback_query.message.edit_text(text=text, reply_markup=kb, parse_mode="Markdown")
        
@handler_router.callback_query(F.data == "add_not")
async def add_notification(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await state.set_state(Registration.waiting_for_time)
    await callback_query.message.answer("Введите время уведомления в формате ЧЧ:ММ (например, 08:30):")
    
@handler_router.message(StateFilter(Registration.waiting_for_time))
async def get_notification_time(message: Message, state: FSMContext, repo: HabitRepository):
    time = message.text
    parts = time.split(":")
    if len(parts) == 2 and all(part.isdigit() for part in parts):
        hour, minute = map(int, parts)
        if 0 <= hour < 24 and 0 <= minute < 60:
            user = await repo.get_or_create_user(message.from_user.id)
            await repo.add_notification(user["id"], hour, minute)
            await message.answer(f"Напоминание успешно добавлено на {hour:02d}:{minute:02d}!")
            await state.clear()
    else:
        await message.answer("Неверный формат времени. Пожалуйста, используйте формат ЧЧ:ММ (например, 08:30).")
        return
        
    
async def send_notifications_for_current_time(bot, repo: HabitRepository):
    async with aiosqlite.connect(repo.db_path) as db:
        # Тот самый магический запрос с JOIN
        query = """
                SELECT users.tg_id 
                FROM notifications 
                JOIN users ON notifications.user_id = users.id 
                WHERE notifications.hour = ? AND notifications.minute = ?
        """
        now = datetime.now()
        current_hour = now.hour 
        current_minute = now.minute
        async with db.execute(query, (current_hour, current_minute)) as cursor:
            # Получаем список всех, кому нужно отправить уведомление прямо сейчас
            users_to_notify = await cursor.fetchall()
            
            for row in users_to_notify:
                tg_id = row[0] # Достаем tg_id из результата
                
                try:
                    # Отправляем сообщение пользователю
                    await bot.send_message(
                        chat_id=tg_id, 
                        text="⏰ Привет! Напоминаю о твоих привычках!"
                    )
                except Exception as e:
                    print(f"Не удалось отправить уведомление {tg_id}: {e}")


    

        
        
        
        
    
    
    
    

    
    

    
    