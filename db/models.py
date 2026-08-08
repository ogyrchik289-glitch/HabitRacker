import aiosqlite
from aiosqlite import Row
from datetime import date

class HabitRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
        
    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tg_id INTEGER UNIQUE 
                )
            """)
            await db.commit()
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    name TEXT,
                    habit_type TEXT,
                    status TEXT,
                    weekdays TEXT,
                    created_at TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            """)
            await db.commit()
            await db.execute("""
                        CREATE TABLE IF NOT EXISTS habit_logs (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            habit_id INTEGER,
                            date TEXT,
                            FOREIGN KEY (habit_id) REFERENCES habits (id) ON DELETE CASCADE
                            )
                            """)
            await db.commit()
            await db.execute("""
                        CREATE TABLE IF NOT EXISTS notifications (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            tg_id INTEGER,
                            user_id INTEGER,
                            hour INTEGER,
                            minute INTEGER,
                            FOREIGN KEY (user_id) REFERENCES users (id),
                            FOREIGN KEY (tg_id) REFERENCES users (tg_id)
                        ) """)
            await db.commit()
    
    async def add_notification(self, user_id: int, hour: int, minute: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("INSERT INTO notifications (user_id, hour, minute) VALUES (?, ?, ?)", (user_id, hour, minute))
            await db.commit()
            
    async def delete_notification(self, notification_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            await db.execute("DELETE FROM notifications WHERE id = ?", (notification_id,))
            await db.commit()
            
    async def get_notifications(self, user_id: int) -> list[Row]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM notifications WHERE user_id = ?", (user_id,))
            notifications = await cursor.fetchall()
            return notifications
    
    async def get_or_create_user(self, tg_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
            user = await cursor.fetchone()
            if user is None: 
                await db.execute("INSERT INTO users (tg_id) VALUES (?)", (tg_id,))
                await db.commit()
                cursor = await db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
                user = await cursor.fetchone()
            return user
        
    async def add_habit(self, user_id: int, name: str, habit_type: str, status: str, weekdays: str | None = None) -> int | None:
        created_at = date.today().isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("INSERT INTO habits (user_id, name, habit_type, status, weekdays, created_at) VALUES (?, ?, ?, ?, ?, ?)", (
                user_id, name, habit_type, status, weekdays, created_at
                ))
            await db.commit()
            return cursor.lastrowid
        
    async def delete_habit(self, habit_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            await db.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
            await db.commit()
            
    async def get_user_habits(self, user_id: int) -> list[Row]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM habits WHERE user_id = ?", (user_id,))
            habits = await cursor.fetchall()
            return habits
        
    async def edit_habit_weekdays(self, habit_id: int, weekdays: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE habits SET weekdays = ? WHERE id = ?", (weekdays, habit_id))
            await db.commit()
            
    async def mark_habit_done(self, habit_id: int, log_date: str) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM habit_logs WHERE habit_id = ? AND date = ?", (habit_id, log_date))
            log = await cursor.fetchone()
            if log is None:
                await db.execute("INSERT INTO habit_logs (habit_id, date) VALUES (?, ?)", (habit_id, log_date))
                await db.commit()
                return True
            else:
                return False
            
    async def is_done_today(self, habit_id: int, log_date: str) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM habit_logs WHERE habit_id = ? AND date = ?" , (habit_id, log_date))
            log = await cursor.fetchone()
            return log is not None
        
    async def get_habit_logs(self, habit_id: int, date_from: str, date_to: str) -> list[Row]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM habit_logs WHERE habit_id = ? AND date BETWEEN ? AND ? ORDER BY date",
                        (habit_id, date_from, date_to))
            logs = await cursor.fetchall()
            return logs
        
    async def get_all_users(self) -> list[Row]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM users")
            users = await cursor.fetchall()
            return users
        
    
        
    

