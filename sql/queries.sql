-- SQL-запросы проекта «Хранилище результатов исследований» (ПР7)
-- Проверка в SQLite CLI:  sqlite3 data/research.sqlite
-- Значения ? передаются параметрами из Python.

-- Запрос 1. Список исследований с категорией и автором (JOIN, ORDER BY)
SELECT researches.id, researches.title, researches.research_date,
       categories.name AS category_name, authors.name AS author_name
FROM researches
JOIN categories ON categories.id = researches.category_id
JOIN authors ON authors.id = researches.author_id
ORDER BY researches.research_date DESC;

-- Запрос 2. Исследования категории (WHERE)
SELECT researches.title, researches.research_date
FROM researches
JOIN categories ON categories.id = researches.category_id
WHERE categories.name = ?
ORDER BY researches.research_date DESC;

-- Запрос 3. Поиск исследований по названию или описанию (LIKE, OR)
SELECT id, title
FROM researches
WHERE title LIKE '%' || ? || '%' OR description LIKE '%' || ? || '%';

-- Запрос 4. Исследования за период (BETWEEN)
SELECT id, title, research_date
FROM researches
WHERE research_date BETWEEN ? AND ?
ORDER BY research_date;

-- Запрос 5. Действующие файлы исследования (WHERE по двум условиям)
-- Используется: researches.views.research_detail
SELECT id, name, extension, size_kb, uploaded_at
FROM files
WHERE research_id = ? AND is_deleted = 0
ORDER BY uploaded_at;

-- Запрос 6. Поиск файлов по формату и размеру (JOIN, параметры)
-- Используется: files.views.file_search
SELECT files.id, files.name, files.extension, files.size_kb,
       researches.title AS research_title
FROM files
JOIN researches ON researches.id = files.research_id
WHERE files.is_deleted = 0
  AND files.extension = ?
  AND files.size_kb BETWEEN ? AND ?
ORDER BY files.size_kb DESC;

-- Запрос 7. Полная информация о файле (JOIN четырёх таблиц)
-- Используется: files.views.file_detail
SELECT files.*, researches.title AS research_title,
       authors.name AS author_name, categories.name AS category_name
FROM files
JOIN researches ON researches.id = files.research_id
JOIN authors ON authors.id = researches.author_id
JOIN categories ON categories.id = researches.category_id
WHERE files.id = ?;

-- Запрос 8. Общая статистика хранилища (агрегатные функции)
SELECT COUNT(*) AS files_total,
       SUM(CASE WHEN is_deleted = 0 THEN 1 ELSE 0 END) AS files_active,
       SUM(CASE WHEN is_deleted = 0 THEN size_kb ELSE 0 END) AS size_kb,
       MAX(size_kb) AS largest_kb
FROM files;

-- Запрос 9. Исследования и объём файлов по категориям (LEFT JOIN, GROUP BY)
-- Используется: researches.views.statistics
SELECT categories.name AS category_name,
       COUNT(DISTINCT researches.id) AS researches_count,
       COUNT(files.id) AS files_count,
       COALESCE(SUM(files.size_kb), 0) AS size_kb
FROM categories
LEFT JOIN researches ON researches.category_id = categories.id
LEFT JOIN files ON files.research_id = researches.id AND files.is_deleted = 0
GROUP BY categories.id, categories.name
ORDER BY researches_count DESC, categories.name;

-- Запрос 10. Количество исследований авторов (GROUP BY)
-- Используется: researches.views.statistics
SELECT authors.name AS author_name, COUNT(researches.id) AS researches_count
FROM authors
LEFT JOIN researches ON researches.author_id = authors.id
GROUP BY authors.id, authors.name
ORDER BY researches_count DESC, authors.name;

-- Запрос 11. Авторы, у которых больше N исследований (HAVING)
-- Используется: researches.views.statistics
SELECT authors.name AS author_name, COUNT(researches.id) AS researches_count
FROM authors
JOIN researches ON researches.author_id = authors.id
GROUP BY authors.id, authors.name
HAVING COUNT(researches.id) > ?;

-- Запрос 12. Файлы по форматам: количество, сумма, средний размер
-- Используется: researches.views.statistics
SELECT extension, COUNT(*) AS files_count, SUM(size_kb) AS size_kb,
       ROUND(AVG(size_kb), 1) AS avg_kb
FROM files
WHERE is_deleted = 0
GROUP BY extension
ORDER BY files_count DESC, extension;

-- Запрос 13. Исследования без загруженных файлов (подзапрос NOT IN)
-- Используется: researches.views.statistics
SELECT id, title
FROM researches
WHERE id NOT IN (SELECT research_id FROM files WHERE is_deleted = 0)
ORDER BY title;
