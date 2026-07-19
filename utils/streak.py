from datetime import date

def calculate_streak(dates: list[str]) -> int:
    if not dates:
        return 0
    objects = dates[::-1]
    if (date.today() - date.fromisoformat(objects[0])).days > 1:
        return 0
    streak = 1
    for i in range(len(objects) - 1):
        if (date.fromisoformat(objects[i]) - date.fromisoformat(objects[i + 1])).days == 1:
            streak += 1
        else:
            break
    return streak
        
        
        
    
    