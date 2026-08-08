import aiohttp 
import asyncio

url = "https://zenquotes.io/api/random"

async def get_motivation_quote():
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                body = data[0]["q"]
                author = data[0]["a"]
                return f"{body}\n\n -{author}"
            else:
                print(f" Неудалось получить ответ API: Статус кода: {response.status}")
                return None
            
async def motivation_task(bot, repo):
    quote = await get_motivation_quote()
    if not quote:
        print("Рассылка отменена: не удалось получить цитату.")
        return

    users = await repo.get_all_users()
    
    for user in users:
        try:
            await bot.send_message(user["tg_id"], text=f"Цитата дня:\n\n{quote}")
        except Exception as e:
            print(f"Не удалось отправить сообщение {user['tg_id']}: {e}")
            
        await asyncio.sleep(0.05)
