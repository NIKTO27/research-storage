"""Демонстрация заданий 5 и 6 (работа с объектами через Django ORM).

Запуск из папки research_storage:
    python manage.py shell -c "exec(open('orm_demo.py', encoding='utf-8').read())"
"""
from datetime import date

from authors.models import Author
from categories.models import Category
from researches.models import Research

print("=" * 60)
print("ЗАДАНИЕ 5. Создание объекта и изменение поля до сохранения")
print("=" * 60)

category = Category.objects.first() or Category.objects.create(name="Биология")
author = Author.objects.first() or Author.objects.create(
    name="Тестовый автор", email="test_author@example.com",
)

# 1. Создаём объект только в памяти Python
research = Research(
    title="Тестовое исследование",
    category=category,
    author=author,
    research_date=date(2025, 1, 1),
)
print("1) Объект создан в памяти:")
print("   title =", research.title)
print("   id    =", research.pk, " <- None: в базе записи ещё нет")

# 2. Меняем значение поля ДО сохранения
research.title = "Рост бактерий"
print("2) Изменили title до сохранения:", research.title)

# 3. Сохраняем
research.save()
print("3) Вызвали save(): id =", research.pk, ", slug =", research.slug)

# 4. Повторно получаем запись из базы
from_db = Research.objects.get(pk=research.pk)
print("4) Запись, заново прочитанная из базы:")
print("   title =", from_db.title)
print("   slug  =", from_db.slug)
print("   Вывод: в базу попало последнее значение title ('Рост бактерий'),")
print("   а первое ('Тестовое исследование') не сохранялось никогда.")

print()
print("=" * 60)
print("ЗАДАНИЕ 6. Изменение существующего объекта")
print("=" * 60)

# 1. Получаем существующий объект из базы
obj = Research.objects.get(pk=research.pk)
print("1) Получили объект из базы: title =", obj.title)

# 2. Меняем поле только в памяти
obj.title = "Новое название"
print("2) Изменили title в памяти:", obj.title)
print("   А в базе сейчас:", Research.objects.get(pk=obj.pk).title,
      " <- база ещё не знает об изменении")

# 3. Сохраняем
obj.save()
print("3) Вызвали save()")

# 4. Повторно получаем запись
updated = Research.objects.get(pk=obj.pk)
print("4) Запись, заново прочитанная из базы:")
print("   title =", updated.title)
print("   slug  =", updated.slug, " <- slug не изменился, он задаётся один раз")

# Удаляем тестовую запись, чтобы не засорять базу при повторных запусках
updated.delete()
print()
print("Тестовая запись удалена.")
