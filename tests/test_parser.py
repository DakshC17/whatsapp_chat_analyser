import unittest

from src.parser import parse_whatsapp_chat


class ParserTests(unittest.TestCase):
    def test_unbracketed_export(self):
        text = "12/25/26, 10:30 AM - Customer: Hello\n12/25/26, 10:31 AM - Team: Hi"
        messages = parse_whatsapp_chat(text)
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["sender"], "Customer")

    def test_bracketed_ios_export_and_seconds(self):
        text = "[12/29/26, 10:14:02 AM] Customer: Hello\n[12/29/26, 10:14:18 AM] Team: Hi"
        messages = parse_whatsapp_chat(text)
        self.assertEqual(len(messages), 2)
        self.assertIn("10:14:02", messages[0]["timestamp"])

    def test_24_hour_iso_export(self):
        text = "2026-12-25, 22:30 - Customer: Hello\n2026-12-25, 22:31:15 - Team: Hi"
        messages = parse_whatsapp_chat(text)
        self.assertEqual(len(messages), 2)

    def test_multiline_message(self):
        text = "12/25/26, 10:30 AM - Customer: First line\nSecond line"
        messages = parse_whatsapp_chat(text)
        self.assertEqual(messages[0]["message"], "First line\nSecond line")


if __name__ == "__main__":
    unittest.main()
