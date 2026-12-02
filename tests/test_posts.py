import unittest
from datetime import datetime

from app import create_app, db
from app.posts.models import Post


class PostTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.addCleanup(db.engine.dispose)

    def add_post(self, title, posted=None, is_active=True):
        with self.app.app_context():
            post = Post(
                title=title,
                content="Повний текст для перевірки.",
                category="news",
                posted=posted,
                is_active=is_active,
            )
            db.session.add(post)
            db.session.commit()
            return post.id

    def test_create_post(self):
        with self.client.session_transaction() as session:
            session["username"] = "user1"

        response = self.client.post("/post/create", data={
            "title": "Тестова публікація",
            "content": "Текст нового поста.",
            "category": "tech",
            "publish_date": "2026-12-02T17:30",
            "enabled": "y",
        })

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/post")

        with self.app.app_context():
            post = db.session.scalar(
                db.select(Post).where(Post.title == "Тестова публікація")
            )
            self.assertIsNotNone(post)
            self.assertEqual(post.author, "user1")
            self.assertEqual(post.posted, datetime(2026, 12, 2, 17, 30))
            self.assertTrue(post.is_active)

    def test_list_shows_active_posts_in_date_order(self):
        self.add_post("Старіша публікація", datetime(2026, 12, 1))
        self.add_post("Новіша публікація", datetime(2026, 12, 2))
        self.add_post("Прихована публікація", datetime(2026, 12, 3), is_active=False)

        response = self.client.get("/post")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Прихована публікація", page)
        self.assertLess(page.index("Новіша публікація"), page.index("Старіша публікація"))

    def test_detail_shows_full_post(self):
        post_id = self.add_post("Пост для перегляду")
        response = self.client.get(f"/post/{post_id}")
        page = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Пост для перегляду", page)
        self.assertIn("Повний текст для перевірки.", page)
        self.assertIn("Anonymous", page)

    def test_update_post(self):
        post_id = self.add_post("Старий заголовок")
        url = f"/post/{post_id}/update"

        form_page = self.client.get(url)
        self.assertEqual(form_page.status_code, 200)
        self.assertIn("Старий заголовок", form_page.get_data(as_text=True))

        response = self.client.post(url, data={
            "title": "Оновлений заголовок",
            "content": "Оновлений текст.",
            "category": "publication",
            "publish_date": "2026-12-02T18:00",
        })

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], f"/post/{post_id}")

        with self.app.app_context():
            post = db.session.get(Post, post_id)
            self.assertEqual(post.title, "Оновлений заголовок")
            self.assertEqual(post.content, "Оновлений текст.")
            self.assertEqual(post.author, "Anonymous")
            self.assertFalse(post.is_active)

    def test_delete_post_requires_confirmation(self):
        post_id = self.add_post("Пост для видалення")
        url = f"/post/{post_id}/delete"

        confirmation = self.client.get(url)
        self.assertEqual(confirmation.status_code, 200)
        self.assertIn("Пост для видалення", confirmation.get_data(as_text=True))
        self.assertEqual(self.client.get(f"/post/{post_id}").status_code, 200)

        response = self.client.post(url)
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/post")
        self.assertEqual(self.client.get(f"/post/{post_id}").status_code, 404)

    def test_missing_post_renders_404(self):
        response = self.client.get("/post/999")

        self.assertEqual(response.status_code, 404)
        self.assertIn("сторінку не знайдено", response.get_data(as_text=True))

    def test_create_rejects_empty_title(self):
        response = self.client.post("/post/create", data={
            "title": "",
            "content": "Текст поста.",
            "category": "other",
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn("Введіть заголовок.", response.get_data(as_text=True))

        with self.app.app_context():
            self.assertEqual(db.session.scalars(db.select(Post)).all(), [])