import unittest

from app.api.auth_routes import _display_name_from_email


class ProfileDisplayNameTests(unittest.TestCase):
    def test_display_name_uses_existing_email_local_part(self):
        self.assertEqual(_display_name_from_email("maya.sharma@example.com"), "Maya Sharma")
        self.assertEqual(_display_name_from_email("ravi_kumar@example.com"), "Ravi Kumar")
        self.assertEqual(_display_name_from_email("alice@example.com"), "Alice")

    def test_missing_email_uses_safe_fallback(self):
        self.assertEqual(_display_name_from_email(None), "there")


if __name__ == "__main__":
    unittest.main()
