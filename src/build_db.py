"""
Скрипт сборки базы данных game-retention-churn-analysis.
Загружает все CSV из data/raw/ в MySQL.

Запуск:
    python src/build_db.py
"""

import os
import glob
import pandas as pd
from sqlalchemy import create_engine, text

# --- НАСТРОЙКИ ПОДКЛЮЧЕНИЯ ---
DB_USER = 'root'
DB_PASSWORD = ''
DB_HOST = 'localhost'
DB_PORT = '3306'
# ВАЖНО: Если в названии базы есть дефисы, при работе с ней в SQL нужно использовать обратные кавычки (``)
DB_NAME = 'game-retention-churn-analysis' 

DATA_DIR = 'data/raw'

# 1. Подключение к серверу MySQL
server_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/"
server_engine = create_engine(server_url)

# 2. Создаём базу данных (экранируем имя бэктиками на случай дефисов)
with server_engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4"))
    print(f"✅ База данных '{DB_NAME}' готова")

# 3. Подключаемся к базе
db_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(db_url)

# 4. Функция для очистки данных
def clean_dataframe(df):
    # В этом проекте важно правильно распарсить даты
    if 'event_date' in df.columns:
        df['event_date'] = pd.to_datetime(df['event_date'], errors='coerce')
    if 'install_date' in df.columns:
        df['install_date'] = pd.to_datetime(df['install_date'], errors='coerce')
        
    df.columns = [c.lower().replace(' ', '_').replace('-', '_') for c in df.columns]
    return df

# 5. Находим все CSV в папке
csv_files = glob.glob(os.path.join(DATA_DIR, '*.csv'))
print(f"🔍 Найдено {len(csv_files)} CSV-файлов:\n")

# 6. Загружаем каждую таблицу
for file_path in csv_files:
    file_name = os.path.basename(file_path)
    
    if 'events' in file_name.lower(): table_name = 'events'
    elif 'users' in file_name.lower(): table_name = 'users'
    else: continue
    
    print(f"📂 Загружаю '{file_name}' → таблица '{table_name}'...")
    
    try:
        # Читаем CSV (sep=';' и decimal=',' как в твоих данных)
        df = pd.read_csv(file_path, sep=';', decimal=',', encoding='utf-8')
        
        # Чистим данные
        df = clean_dataframe(df)
        
        # Загружаем в MySQL
        df.to_sql(table_name, engine, if_exists='replace', index=False, chunksize=5000)
        print(f"   ✅ {len(df):,} строк, {len(df.columns)} колонок\n")
        
    except Exception as e:
        print(f"   ❌ Ошибка: {e}\n")

# 7. Проверка
print("\n" + "="*50)
print("🔍 ПРОВЕРКА ТАБЛИЦ В БАЗЕ:")
print("="*50)
with engine.connect() as conn:
    # В MySQL команда SHOW TABLES работает в контексте выбранной базы, 
    # но так как мы уже подключились к базе через engine, она сработает.
    result = conn.execute(text("SHOW TABLES"))
    tables = [row[0] for row in result]
    for table in tables:
        count = conn.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar()
        print(f"   📊 {table}: {count:,} строк")

print("\n🎉 База данных успешно собрана!")