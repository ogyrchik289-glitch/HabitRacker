from config import BOT_TOKEN, DB_PATH
from db.models import HabitRepository
from aiogram import Dispatcher, Bot
from handlers.handlers import handler_router
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from handlers.quotes import motivation_task
from handlers.handlers import send_notifications_for_current_time
import datetime
import asyncio

async def main():
    repo = HabitRepository(DB_PATH)
    await repo.init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(handler_router)
    scheduler = AsyncIOScheduler()
    now = datetime.now()
    current_hour = now.hour
    current_minute = now.minute
    scheduler.add_job(
        send_notifications_for_current_time,
        trigger="cron",
        minute="*",
        kwargs={"bot": bot, "current_hour": current_hour, "current_minute": current_minute, "repo": repo}
        
    )
    scheduler.add_job(
        motivation_task,
        trigger="cron",
        hour="10,15,20",
        minute="00",
        kwargs={"bot": bot, "repo": repo}
    )
    scheduler.start()
    await dp.start_polling(bot)
    
    
if __name__ == "__main__":
    asyncio.run(main())