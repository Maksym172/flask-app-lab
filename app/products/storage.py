from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from threading import Lock

from flask import current_app
from tinydb import TinyDB


DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "products.json"
DB_LOCK = Lock()

INITIAL_PRODUCTS = [
    {
        "id": 1,
        "name": "Laptop",
        "price": 1200,
        "content": "Потужний ноутбук з процесором Intel Core i7, 16 ГБ оперативної пам’яті та SSD на 512 ГБ.",
        "category": "Ноутбуки",
        "quantity": 1,
        "image": "",
    },
    {
        "id": 2,
        "name": "Phone",
        "price": 800,
        "content": "Смартфон із 6.5-дюймовим OLED-дисплеєм, подвійною камерою та акумулятором на 5000 мА·год.",
        "category": "Смартфони",
        "quantity": 1,
        "image": "",
    },
    {
        "id": 3,
        "name": "PC",
        "price": 1800,
        "content": "Настільний комп’ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD.",
        "category": "Комп’ютери",
        "quantity": 1,
        "image": "",
    },
]


@contextmanager
def open_products():
    db_path = Path(current_app.config.get("PRODUCTS_DB_PATH", DEFAULT_DB_PATH))
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with DB_LOCK, TinyDB(db_path, encoding="utf-8", ensure_ascii=False, indent=2) as db:
        needs_initial_data = "products" not in db.tables()
        products = db.table("products")

        if needs_initial_data:
            created_at = datetime.now().astimezone().isoformat(timespec="seconds")
            products.insert_multiple(
                {**product, "created_at": created_at}
                for product in INITIAL_PRODUCTS
            )

        yield products