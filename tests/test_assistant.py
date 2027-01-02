import unittest
from app.assistant import answer, handler

class Quality(unittest.TestCase):
    def test_right_document(self):
        cases = {"My till is offline": "till-offline.md",
                 "I forgot my password": "password-reset.md",
                 "The receipt printer is not printing": "printer.md",
                 "Generate end till report before final pickup": "end-till-report.md"}
        for question, source in cases.items():
            self.assertEqual(answer(question)["source"], source, question)

    def test_unknown_question(self):
        self.assertIsNone(answer("When is the Christmas party?")["source"])

    def test_bad_request(self):
        self.assertEqual(handler({"body": "nope"}, None)["statusCode"], 400)

if __name__ == "__main__":
    unittest.main()