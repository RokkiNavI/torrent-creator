# Torrent Creator

Приложение для Windows с двумя режимами.

- **Торрент** — создаёт `.torrent` и magnet-ссылку для файла или папки.
- **Общая папка** — раздаёт выбранную папку по локальной сети. Остальные в той же Wi-Fi открывают ссылку в браузере и скачивают файлы. Интернет и публичные трекеры не нужны.

## Установка

Нужен Python 3.11+.

```bash
git clone https://github.com/RokkiNavI/torrent-creator.git
cd torrent-creator
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python create_torrent.py
```

В режиме общей папки Windows может спросить доступ для Python в брандмауэре. Разреши его в частной сети, иначе ссылку увидят только на этом же компьютере.

Эффект стекла рассчитан на Windows.
