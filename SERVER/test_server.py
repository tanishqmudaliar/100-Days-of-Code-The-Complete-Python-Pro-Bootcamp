"""Run from the repository root with python -m unittest SERVER.test_server."""
import unittest
from unittest.mock import patch

from SERVER import app as server


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.client = server.app.test_client()

    def tearDown(self):
        for session in server.SESSIONS.values():
            session.close()
        server.SESSIONS.clear()
        server.GUI_STATE.clear()

    def test_catalog(self):
        page = self.client.get("/").get_data(as_text=True)
        for day in (*range(1, 20), "3-python-pizza", "20-21", *range(22, 33)):
            self.assertIn(f'href="/day-{day}"', page)
        self.assertEqual(self.client.get("/no-such-project").status_code, 404)

    def test_arcade(self):
        for day, game in [("19", "race"), ("20-21", "snake"), ("22", "rally"), ("23", "crossing")]:
            page = self.client.get(f"/day-{day}").get_data(as_text=True)
            self.assertIn(f'data-game="{game}"', page)
            self.assertIn("/static/arcade.js", page)
            self.assertIn("View source", page)
        self.assertFalse(server.SESSIONS)

    def test_archive(self):
        cases = {
            "1": (["Pune", "Rex"], "Pune Rex"),
            "2": (["100", "10", "2"], "55.0"),
            "3": (["left", "wait", "yellow"], "You win"),
            "3-python-pizza": (["M", "Y", "N"], "$23"),
            "4": (["1"], "Computer chose"),
            "5": (["8", "2", "3"], "Run again"),
            "6": ([], "This is the first function"),
            "7": (["!"] * 6, "YOU LOSE"),
            "8": (["decode", "khoor", "3", "no"], "hello"),
            "9": (["Max", "50", "yes", "Sam", "20", "no"], "winner is Max"),
            "10": (["7", "3", "+", "n"], "10"),
            "11": (["n"], "Game Over"),
            "12": (["hard"] + ["0"] * 5, "out of guesses"),
            "13": (["12", "250"], "3000"),
            "14": (["X"], "Sorry"),
            "15": (["report", "off"], "Water: 900"),
        }
        for slug, (answers, expected) in cases.items():
            with self.subTest(day=slug):
                url = "/day-" + slug
                page = self.client.get(url)
                for answer in answers:
                    self.assertIn(b"Your answer", page.data)
                    session_id = next(iter(server.SESSIONS))
                    page = self.client.post(url, data={"session_id": session_id, "input": answer})
                self.assertIn(expected, page.get_data(as_text=True))
                self.assertIn(b"Run again", page.data)
                self.assertNotIn(b"Traceback", page.data)
                self.assertFalse(server.SESSIONS)

    def test_labs(self):
        page = self.client.get("/day-18")
        self.assertEqual(page.data.count(b"<option"), 8)
        self.assertIn(b"data-palette=", page.data)
        page = self.client.get("/day-25")
        self.assertEqual(page.data.count(b"data-state="), 28)
        self.assertIn(b'translate(112,411.5)', page.data)
        with self.client.get("/day-25/assets/blank_states_img.gif") as image:
            self.assertEqual(image.mimetype, "image/gif")

    def test_console(self):
        for day, answers in [(16, ["report", "off"]), (17, ["True"] * 12),
                             (26, ["hi"]), (30, ["123", "hi"])]:
            with self.subTest(day=day):
                url = f"/day-{day}"
                page = self.client.get(url)
                for answer in answers:
                    self.assertIn(b"Your answer", page.data)
                    session_id = next(iter(server.SESSIONS))
                    page = self.client.post(url, data={"session_id": session_id, "input": answer})
                self.assertIn(b"Run again", page.data)
                self.assertNotIn(b"Traceback", page.data)
                self.assertNotIn(b"exceeded", page.data)
                self.assertFalse(server.SESSIONS)

    def test_editors(self):
        with patch.object(server, "ProjectSession", side_effect=AssertionError):
            for day, token in ((24, "[name]"), (32, "[NAME]")):
                url = f"/day-{day}"
                self.assertIn(token.encode(), self.client.get(url).data)
                page = self.client.post(url, data={"starting_letter": "Hi " + token,
                                                   "invited_names": "Sam\nAlex"})
                self.assertIn(b"Hi Sam", page.data)
                self.assertIn(b"Hi Alex", page.data)

    def test_gui(self):
        for day in (27, 28, 29, 31):
            self.assertEqual(self.client.get(f"/day-{day}").status_code, 200)
        session_id = next(iter(server.GUI_STATE))
        with patch.object(server, "load_flashy_deck", side_effect=AssertionError):
            for action in ("next", "known"):
                page = self.client.post(f"/day-31/{action}", json={"session_id": session_id})
                self.assertIn("Word", page.get_json()["card"])
        self.assertEqual(self.client.post("/day-28/next", json={}).status_code, 404)

    def test_assets(self):
        for path in ("day-28/assets/tomato.png", "day-29/assets/logo.png",
                     "day-31/assets/images/card_front.png"):
            with self.client.get("/" + path) as page:
                self.assertEqual(page.status_code, 200)
        for path in ("day-32/assets/.env", "day-32/assets/birthdays.csv", "day-29/assets/data.json"):
            self.assertEqual(self.client.get("/" + path).status_code, 404)
