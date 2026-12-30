"""Verify the four SOL paperbacks are uniquely linked in the portal catalogue."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

EXPECTED = {
    "Chroniques du Feuch": "https://www.amazon.fr/dp/B0HVQ38HNN",
    "La Grammaire du réel": "https://www.amazon.fr/dp/B0HVQ7Z5BB",
    "Flûte et Re-Flûte !": "https://www.amazon.fr/dp/B0HRVW1KS1",
    "Carrément !": "https://www.amazon.fr/dp/B0HWYRV9C6",
}


class BookParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = []
        self.card = None
        self.title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "book-card" in attrs.get("class", "").split():
            self.card = {"title": "", "links": []}
        elif self.card is not None and tag == "h3":
            self.title = True
        elif self.card is not None and tag == "a":
            self.card["links"].append(attrs.get("href"))

    def handle_data(self, data):
        if self.card is not None and self.title:
            self.card["title"] += data

    def handle_endtag(self, tag):
        if tag == "h3":
            self.title = False
        elif tag == "article" and self.card is not None:
            self.card["title"] = self.card["title"].strip()
            self.cards.append(self.card)
            self.card = None


class CatalogueTest(unittest.TestCase):
    def test_sol_books_have_distinct_verified_urls(self):
        parser = BookParser()
        parser.feed((Path(__file__).resolve().parents[1] / "dist/index.html").read_text(encoding="utf-8"))
        links = [link for card in parser.cards for link in card["links"]]
        for title, expected in EXPECTED.items():
            cards = [card for card in parser.cards if card["title"] == title]
            self.assertEqual(len(cards), 1, title)
            self.assertIn(expected, cards[0]["links"])
            self.assertEqual(links.count(expected), 1, title)
        self.assertEqual(len(set(EXPECTED.values())), 4)


if __name__ == "__main__":
    unittest.main()
