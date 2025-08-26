# bot/config.py
import os
from dotenv import load_dotenv


load_dotenv()


BOT_TOKEN = os.getenv("8100047067:AAGD2xw_-zzczbs3jwX0u2e9EfPolXUJMSI", "8100047067:AAGD2xw_-zzczbs3jwX0u2e9EfPolXUJMSI")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://YOUR_USERNAME.github.io/sky-dash/") # o'yin URL
ADMIN_ID = int(os.getenv("ADMIN_ID", "0")) # ixtiyoriy
DOUBLE_COIN_PREMIUM = True # Premium foydalanuvchi uchun 2x coin (flag)
DAILY_BONUS = 100 # har kuni beriladigan coin
REFERRAL_BONUS = 150 # taklif qilgan va kelgan uchun
ENERGY_MAX = 10
ENERGY_REFILL_MINUTES = 10




<!-- ========================= 3) bot/db.py ========================= -->
# bot/db.py
import aiosqlite
from datetime import datetime, timedelta


DB_PATH = "sky_dash.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
user_id INTEGER PRIMARY KEY,
username TEXT,
coins INTEGER DEFAULT 0,
energy INTEGER DEFAULT 10,
last_bonus DATE,
referred_by INTEGER,
premium INTEGER DEFAULT 0
);


CREATE TABLE IF NOT EXISTS scores (
user_id INTEGER,
score INTEGER,
ts DATETIME DEFAULT CURRENT_TIMESTAMP
);
""" 
async def init_db():
await db.commit()


async def add_coins(user_id:int, amount:int):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET coins = COALESCE(coins,0) + ? WHERE user_id=?", (amount, user_id))
await db.commit()


async def set_username(user_id:int, username:str|None):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET username=? WHERE user_id=?", (username, user_id))
await db.commit()


async def take_energy(user_id:int, n:int=1):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET energy = MAX(0, COALESCE(energy,0) - ?) WHERE user_id=?", (n, user_id))
await db.commit()


async def give_energy(user_id:int, n:int):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET energy = MIN(energy + ?, ? ) WHERE user_id=?", (n, 10, user_id))
await db.commit()


async def set_energy(user_id:int, val:int):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET energy=? WHERE user_id=?", (val, user_id))
await db.commit()


async def set_premium(user_id:int, flag:int):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("UPDATE users SET premium=? WHERE user_id=?", (flag, user_id))
await db.commit()


async def can_take_daily_bonus(user_id:int)->bool:
async with aiosqlite.connect(DB_PATH) as db:
db.row_factory = aiosqlite.Row
cur = await db.execute("SELECT last_bonus FROM users WHERE user_id=?", (user_id,))
row = await cur.fetchone()
if not row or not row["last_bonus"]:
return True
last = datetime.fromisoformat(row["last_bonus"]) if isinstance(row["last_bonus"], str) else row["last_bonus"]
return datetime.utcnow().date() > last


async def give_daily_bonus(user_id:int, amount:int):
async with aiosqlite.connect(DB_PATH) as db:
today = datetime.utcnow().date().isoformat()
await db.execute("UPDATE users SET coins=COALESCE(coins,0)+?, last_bonus=? WHERE user_id=?",
(amount, today, user_id))
await db.commit()


async def save_score(user_id:int, score:int):
async with aiosqlite.connect(DB_PATH) as db:
await db.execute("INSERT INTO scores(user_id, score) VALUES(?,?)", (user_id, score))
await db.commit()


async def top_scores(limit:int=20):
async with aiosqlite.connect(DB_PATH) as db:
db.row_factory = aiosqlite.Row
cur = await db.execute("""
SELECT u.user_id, u.username, MAX(s.score) AS best
FROM scores s JOIN users u ON u.user_id=s.user_id
GROUP BY u.user_id, u.username
ORDER BY best DESC
LIMIT ?
""", (limit,))
return await cur.fetchall()