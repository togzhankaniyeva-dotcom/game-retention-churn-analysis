-- ==========================================================
-- ЭТАП 2: СБОР И ВЫГРУЗКА ДАННЫХ (Критерий 4)
-- ==========================================================

-- Запрос 1: Общая активность игроков (JOIN + агрегаты + HAVING)
-- Здесь мы используем: JOIN (связь events и users), GROUP BY, HAVING, 
-- агрегатные функции SUM, MAX, MIN, AVG.
WITH user_sessions AS (
    SELECT 
        e.user_id,
        u.install_date,
        COUNT(e.event_type) AS total_sessions,
        COUNT(DISTINCT DATE(e.event_date)) AS active_days
    FROM events e
    JOIN users u ON e.user_id = u.user_id
    GROUP BY e.user_id, u.install_date
)
SELECT 
    active_days,
    COUNT(user_id) AS users_count,
    ROUND(AVG(total_sessions), 2) AS avg_sessions_per_user,
    MAX(total_sessions) AS max_sessions_per_user,
    MIN(total_sessions) AS min_sessions_per_user -- Та самая функция MIN
FROM user_sessions
GROUP BY active_days
HAVING active_days >= 3
ORDER BY active_days;

-- ==========================================================
-- Запрос 2: Когортный анализ Retention (CTE + JOIN + Оконные функции)
-- Здесь мы используем: CTE, JOIN, DATEDIFF и агрегацию.
WITH retention_calc AS (
    SELECT 
        u.user_id,
        DATE(u.install_date) AS install_date,
        DATE(e.event_date) AS login_date,
        DATEDIFF(DATE(e.event_date), DATE(u.install_date)) AS days_since_install
    FROM users u
    JOIN events e ON u.user_id = e.user_id
)
SELECT 
    install_date,
    COUNT(DISTINCT user_id) AS cohort_size,
    COUNT(DISTINCT CASE WHEN days_since_install = 1 THEN user_id END) AS day_1_retention,
    COUNT(DISTINCT CASE WHEN days_since_install = 3 THEN user_id END) AS day_3_retention,
    COUNT(DISTINCT CASE WHEN days_since_install = 7 THEN user_id END) AS day_7_retention
FROM retention_calc
GROUP BY install_date
ORDER BY install_date;

-- ==========================================================
-- Запрос 3: Ранжирование игроков по активности (Оконные функции RANK/ROW_NUMBER)
-- Здесь мы используем: оконные функции RANK() OVER и ROW_NUMBER() OVER.
WITH player_activity AS (
    SELECT 
        user_id,
        COUNT(DISTINCT DATE(event_date)) AS active_days
    FROM events
    GROUP BY user_id
)
SELECT 
    user_id,
    active_days,
    RANK() OVER (ORDER BY active_days DESC) AS rank_position,
    ROW_NUMBER() OVER (ORDER BY active_days DESC) AS row_num
FROM player_activity
LIMIT 10;

-- ==========================================================
-- Запрос 4: Накопительный итог (Оконная функция SUM() OVER)
-- Здесь мы используем: оконную функцию SUM() OVER и агрегацию.
WITH daily_installs AS (
    SELECT 
        DATE(install_date) AS install_date,
        COUNT(user_id) AS daily_installs
    FROM users
    GROUP BY DATE(install_date)
)
SELECT 
    install_date,
    daily_installs,
    SUM(daily_installs) OVER (ORDER BY install_date) AS cumulative_installs
FROM daily_installs
ORDER BY install_date;