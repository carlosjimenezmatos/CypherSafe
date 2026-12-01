
import unittest

from categories import (
    categorise_website,
    extract_domain,
    get_categories
)


class TestCategories(unittest.TestCase):

    def test_social_media(self):
        self.assertEqual(
            categorise_website("instagram.com"),
            "Social Media"
        )

    def test_email(self):
        self.assertEqual(
            categorise_website("gmail.com"),
            "Email"
        )

    def test_shopping(self):
        self.assertEqual(
            categorise_website("amazon.co.uk"),
            "Shopping"
        )

    def test_banking(self):
        self.assertEqual(
            categorise_website("revolut.com"),
            "Banking & Finance"
        )

    def test_unknown_website(self):
        self.assertEqual(
            categorise_website("example.com"),
            "Other"
        )

    def test_full_url(self):
        self.assertEqual(
            categorise_website(
                "https://www.netflix.com/login"
            ),
            "Entertainment"
        )

    def test_domain_extraction(self):
        self.assertEqual(
            extract_domain("https://github.com/login"),
            "github.com"
        )

    def test_category_list(self):
        self.assertIn("Other", get_categories())

    def test_case_insensitive(self):
        self.assertEqual(
            categorise_website("INSTAGRAM.COM"),
            "Social Media"
        )

    def test_misleading_domain(self):
        self.assertEqual(
            categorise_website("instagram.com.example.com"),
            "Other"
        )


if __name__ == "__main__":
    unittest.main()
