from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

button_add = InlineKeyboardButton(
    text="Добавить привычку📋📝",
    callback_data="add_habit"
)
button_list = InlineKeyboardButton(
    text="Список привычек📂",
    callback_data="list_habits"
    
)
button_done = InlineKeyboardButton(
    text="Отметить выполненной✅",
    callback_data="habit_done"
    
)
button_delete = InlineKeyboardButton(
    text="Удалить привычку❌",
    callback_data="delete_habit"
    
)

daily_statistic = InlineKeyboardButton(
    text="Ежедневная статистика📋",
    callback_data="daily"
)

weekly_statistic = InlineKeyboardButton(
    text="Статистика за неделю📋",
    callback_data="weekly"
)

monthly_statistic = InlineKeyboardButton(
    text="Статистика за месяц",
    callback_data="monthly"
)

total_statistic = InlineKeyboardButton(
    text="Статистика за всё время📋",
    callback_data="total"
)

menu_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [button_add],
    [button_list]
    ])

streak_keyboard = InlineKeyboardButton(
    text="Посмотреть стрик🔥",
    callback_data="streak"
)

statistic_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [daily_statistic, weekly_statistic],
    [monthly_statistic, total_statistic],
    [streak_keyboard]
])

def build_habit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Отметить", callback_data=f"done_{habit_id}"),
            InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete_{habit_id}")
        ]
    ])
    
def build_habit_done(habit_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Уже отмечено", callback_data="noop"),
            InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete_{habit_id}")]
    ])
    
add_not = InlineKeyboardButton(
    text="Добавить напоминание⏰",
    callback_data="add_not"
)

delete_not = InlineKeyboardButton(
    text="Удалить напоминание🔕",
    callback_data="delete_not"   
)

list_not = InlineKeyboardButton(
    text="Список напоминаний📋",
    callback_data="list_not"
)

notifications_kb = InlineKeyboardMarkup(inline_keyboard=[
    [list_not, add_not],
])

def build_notifications_keyboard(notifications: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for note in notifications:
        time_str = f"{note['hour']:02d}:{note['minute']:02d}"
        builder.button(
            text=f"❌ Удалить {time_str}", 
            callback_data=f"delnote_{note['id']}"
        )
    builder.adjust(1) 
    builder.row(
        InlineKeyboardButton(text="🔙 Назад", callback_data="menu")
    )
    
    return builder.as_markup()