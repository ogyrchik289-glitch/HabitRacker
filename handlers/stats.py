import matplotlib.pyplot as plt
import io
from datetime import date, timedelta
from db.models import HabitRepository


async def get_data(habits: list, repo: HabitRepository, days_count) -> dict:
    date_range = [(date.today() - timedelta(days=i)).isoformat() for i in range(days_count - 1, -1, -1)]
    data = {}
    for day in date_range:
        percentage = await get_completion_for_day(habits, day, repo)
        data[day] = percentage
    
    return data
        
async def get_data_from_date(habits: list, repo: HabitRepository, start_date: str):
    start = date.fromisoformat(start_date) 
    today = date.today()
    days_count = (today - start).days + 1
    date_range = [(start + timedelta(days=i)).isoformat() for i in range(days_count)]

    data = {}
    for day in date_range:
        percentage = await get_completion_for_day(habits, day, repo)
        data[day] = percentage
    return data      


async def get_completion_for_day(habits: list, day: str, repo: HabitRepository) -> float | None:
    completed = 0
    for habit in habits:
        done = await repo.is_done_today(habit["id"], day)
        if done:
            completed += 1
            
    return (completed / len(habits)) * 100 

def build_weekly_chart(data: dict) -> io.BytesIO:
    dates = list(data.keys())
    percents = list(data.values())
    labels = [date.fromisoformat(d).strftime("%a") for d in dates]
    plt.figure(figsize=(8, 5))
    plt.bar(labels, percents, color="skyblue")
    plt.ylim(0, 100)
    plt.ylabel(" % выполнения ")
    plt.title("Продуктивность за последнюю неделю")
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close()
    return buf


def build_line_chart(data: dict, title: str) -> io.BytesIO:
    dates = list(data.keys())
    percents = list(data.values())

    plt.figure(figsize=(10, 5))
    plt.plot(dates, percents, marker="o", color="skyblue")
    plt.ylim(0, 100)
    plt.ylabel("% выполнения")
    plt.title(title)
    plt.xticks(rotation=45)

    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    plt.close()
    return buf
    