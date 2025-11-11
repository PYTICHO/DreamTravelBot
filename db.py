import os, logging, asyncpg, asyncio
from dotenv import load_dotenv

load_dotenv()

db: asyncpg.Pool | None = None

async def init_db():
    global db
    
    if db:
        return db  # уже инициализирован
    try:
        # Создаем БД если нет
        sys_conn = await asyncpg.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database="postgres",   # системная база всегда есть
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT")
        )
        db_name = os.getenv("DB_NAME")
        exists = await sys_conn.fetchval("SELECT 1 FROM pg_database WHERE datname = $1", db_name)
        if not exists:
            await sys_conn.execute(f'CREATE DATABASE "{db_name}";')
            logging.info(f"✅ База данных {db_name} создана")
        await sys_conn.close()


        # Подключение с параметрами
        db = await asyncpg.create_pool(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT")
        )

        #Создание таблицы если ее нет:
        async with db.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    telegram_id BIGINT UNIQUE NOT NULL,
                    username TEXT
                );
            ''')
        logging.info("✅Инициализация БД прошла успешно")
    except:
        logging.exception("⛔️Ошибка при инициализации БД")

    return db

    
async def get_db():
    """Гарантирует, что пул инициализирован."""
    global db
    if db is None:
        await init_db()
    return db