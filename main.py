from config import BOT_TOKEN, DB_PATH
from db.models import HabitRepository
from aiogram import Dispatcher, Bot
from handlers.handlers import handler_router

async def main():
    repo = HabitRepository(DB_PATH)
    await repo.init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(handler_router)
    await dp.start_polling(bot, repo=repo)
    
if __name__ == "__main__":
    import asyncio
    asyncio.run(main())