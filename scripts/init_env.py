"""Создать локальный .env с новым случайным ключом, сохранив существующий файл."""
from pathlib import Path
import secrets

root = Path(__file__).resolve().parent.parent
target = root / ".env"
if target.exists():
    print(".env уже существует; файл сохранён без изменений.")
else:
    content = (root / ".env.example").read_text().replace("CHANGE_ME", secrets.token_urlsafe(50))
    with target.open("x", encoding="utf-8") as file:
        file.write(content)
    target.chmod(0o600)
    print("Локальный .env создан.")
