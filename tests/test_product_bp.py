import unittest
from base64 import b64decode
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import app


class ProductBlueprintTests(unittest.TestCase):
    def setUp(self):
        temp_directory = self.enterContext(TemporaryDirectory())
        root = Path(temp_directory)
        self.uploads = root / "uploads"

        self.enterContext(patch.dict(app.config, {
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "PRODUCTS_DB_PATH": root / "products.json",
            "PRODUCT_UPLOAD_FOLDER": self.uploads,
        }))

        self.client = app.test_client()
        self.product_data = {
            "name": "Тестова миша",
            "content": "Бездротова миша",
            "price": "199.99",
            "category": "Аксесуари",
            "quantity": "0",
        }

    def create_product(self, with_image=False):
        data = self.product_data.copy()

        if with_image:
            png = b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
                "/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
            )
            data["image"] = (BytesIO(png), "mouse.png")

        response = self.client.post("/product/add", data=data)

        self.assertEqual(response.status_code, 303)
        self.assertRegex(response.headers["Location"], r"^/product/[0-9]+$")
        return response.headers["Location"]

    def test_product_list(self):
        response = self.client.get("/product")

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        for name in ("Laptop", "Phone", "PC"):
            self.assertIn(name, page)

    def test_product_detail(self):
        response = self.client.get("/product/1")

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Laptop", page)
        self.assertIn("1200", page)
        self.assertIn("Intel Core i7", page)

    def test_product_not_found(self):
        response = self.client.get("/product/999")

        self.assertEqual(response.status_code, 404)

    def test_product_create(self):
        url = self.create_product(with_image=True)
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("Тестова миша", page)
        self.assertIn("199.99", page)
        self.assertIn("Кількість:</strong> 0", page)

        images = list(self.uploads.glob("*.png"))
        self.assertEqual(len(images), 1)
        self.assertIn(f"uploads/{images[0].name}", page)

    def test_product_rejects_invalid_price(self):
        data = {**self.product_data, "price": "199.999"}
        response = self.client.post("/product/add", data=data)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Ціна може мати до двох знаків", response.get_data(as_text=True))
        self.assertNotIn(
            "Тестова миша",
            self.client.get("/product").get_data(as_text=True),
        )

    def test_product_edit_keeps_image(self):
        url = self.create_product(with_image=True)
        image = next(self.uploads.glob("*.png"))

        form_page = self.client.get(f"{url}/edit")
        self.assertEqual(form_page.status_code, 200)
        self.assertIn("Тестова миша", form_page.get_data(as_text=True))

        data = {**self.product_data, "name": "Оновлена миша", "quantity": "5"}
        response = self.client.post(f"{url}/edit", data=data)

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], url)
        page = self.client.get(url).get_data(as_text=True)
        self.assertIn("Оновлена миша", page)
        self.assertIn("Кількість:</strong> 5", page)
        self.assertIn(f"uploads/{image.name}", page)
        self.assertTrue(image.exists())

    def test_product_delete(self):
        url = self.create_product(with_image=True)
        image = next(self.uploads.glob("*.png"))

        response = self.client.post(f"{url}/delete", data={"submit": "Видалити"})

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/product")
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertFalse(image.exists())