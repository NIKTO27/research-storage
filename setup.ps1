# Первичная настройка «Сервиса хранения результатов исследований» (Windows PowerShell)
# Запуск из папки проекта:  powershell -ExecutionPolicy Bypass -File setup.ps1

$ErrorActionPreference = "Stop"

if (-not (Test-Path "venv")) {
    Write-Host "Создание виртуального окружения..."
    py -m venv venv
}

Write-Host "Установка зависимостей..."
& .\venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "Создание базы SQLite из JSON (ПР7)..."
& .\venv\Scripts\python.exe -m db.import_json

Write-Host "Применение миграций Django..."
& .\venv\Scripts\python.exe manage.py migrate

Write-Host "Перенос данных в модели Django (ПР9)..."
& .\venv\Scripts\python.exe manage.py transfer_pr7_data

Write-Host ""
Write-Host "Готово. Создайте администратора:  .\venv\Scripts\python.exe manage.py createsuperuser"
Write-Host "Запуск сервера:                    .\venv\Scripts\python.exe manage.py runserver"
