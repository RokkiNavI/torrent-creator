# Torrent Creator

Небольшое приложение для Windows: выбираешь файл или папку и получаешь свой `.torrent` и magnet-ссылку.

## Что умеет

- файл или папка как источник
- несколько тем
- свой фон
- комментарий, список трекеров и приватный флаг
- прогресс хеширования

## Установка

Нужен Python 3.11+.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install customtkinter pywinstyles torf Pillow
