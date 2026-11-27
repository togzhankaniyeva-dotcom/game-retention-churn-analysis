"""
Скрипт сборки базы данных game-retention-churn-analysis.
Загружает CSV из data/raw/ в MySQL.

Запуск:
    python src/build_db.py
"""

import os
import pandas as pd
from sqlalchemy import create_engine, text

# Настройки подключения к MySQL (по умолчанию для XAMPP)
DB_USER = 'root'
DB_PASSWORD = ''
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'game-retention-churn-analysis'

DATA_DIR = 'data/raw'

# 1. Подключение к серверу MySQL
server_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/"
server_engine = create_engine(server_url)

# 2. Создаём базу данных
with server_engine.connect() as conn:
    # Обрати внимание: название базы в кавычках ``, так как в нем есть дефисы
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4"))
    print(f"✅ База данных '{DB_NAME}' готова")

# 3. Подключаемся к базе
db_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(db_url)

# 4. Загружаем таблицу users
print("📂 Загружаю users.csv...")
df_users = pd.read_csv(os.path.join(DATA_DIR, 'users.csv'), sep=';')
# Приводим дату к нормальному формату
df_users['install_date'] = pd.to_datetime(df_users['install_date'], format='%d.%m.%Y')
df_users.to_sql('users', engine, if_exists='replace', index=False)
print(f"   ✅ Загружено {len(df_users):,} строк в таблицу 'users'")

# 5. Загружаем таблицу events
print("📂 Загружаю events.csv...")
df_events = pd.read_csv(os.path.join(DATA_DIR, 'events.csv'), sep=';')
df_events['event_date'] = pd.to_datetime(df_events['event_date'])
df_events.to_sql('events', engine, if_exists='replace', index=False)
print(f"   ✅ Загружено {len(df_events):,} строк в таблицу 'events'")

# 6. Проверка
print("\n" + "="*50)
print("🔍 ПРОВЕРКА ТАБЛИЦ В БАЗЕ:")
print("="*50)
with engine.connect() as conn:
    for table in ['users', 'events']:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        print(f"   📊 {table}: {count:,} строк")

print("\n🎉 База данных для проекта GameDev успешно собрана!")