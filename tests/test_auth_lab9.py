import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from app import create_app, db
from app.config import CONFIGS
from app.users.models import User


class AuthLab9Tests(unittest.TestCase):
    def setUp(self):
        with patch.object(
            CONFIGS["testing"], "SQLALCHEMY_DATABASE_URI", "sqlite:///:memory:"
        ):
            self.app = create_app("testing")

        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.credentials = {
            "username": "test_lab9",
            "password": "TestLab9Pass123",
        }

        with self.app.app_context():
            db.create_all()

    def register(self):
        return self.client.post(
            "/users/register",
            data={
                **self.credentials,
                "email": "test_lab9@example.com",
                "confirm_password": self.credentials["password"],
            },
        )

    def test_registration_and_login_pages_open(self):
        for path in ("/users/register", "/users/login"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_registration_saves_user_and_password_hash(self):
        response = self.register()
        self.assertEqual(response.status_code, 303)
        self.assertEqual(urlsplit(response.headers["Location"]).path, "/users/login")

        with self.app.app_context():
            user = db.session.scalar(
                db.select(User).where(User.username == self.credentials["username"])
            )
            self.assertIsNotNone(user)
            self.assertEqual(user.email, "test_lab9@example.com")
            self.assertNotEqual(user.password, self.credentials["password"])
            self.assertTrue(user.check_password(self.credentials["password"]))

    def test_login_and_logout(self):
        self.assertEqual(self.register().status_code, 303)

        response = self.client.post("/users/login", data=self.credentials)
        self.assertEqual(response.status_code, 303)
        self.assertEqual(urlsplit(response.headers["Location"]).path, "/users/account")
        self.assertEqual(self.client.get("/users/account").status_code, 200)
        self.assertEqual(self.client.get("/users/list").status_code, 200)

        response = self.client.post("/users/logout")
        self.assertIn(response.status_code, (302, 303))
        self.assertEqual(urlsplit(response.headers["Location"]).path, "/users/login")

        for path in ("/users/account", "/users/profile", "/users/list"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(
                    urlsplit(response.headers["Location"]).path, "/users/login"
                )


if __name__ == "__main__":
    unittest.main()
