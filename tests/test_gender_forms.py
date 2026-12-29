import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import gift_album as g  # noqa: E402

CAR = {"reader": "she", "title": "6 סימנים שהפכת לאמא שלך", "caption": "שלחי לאחות שלך",
       "slides": [{"head": "שלחי לאחות\nשלך", "line": "״תבואו כולכם״"}]}


class GenderForms(unittest.TestCase):
    def test_feminine_passes_and_quotes_are_left_alone(self):
        self.assertEqual(g.gender_issues(CAR), [])

    def test_plural_in_a_carousel_about_a_woman_fails(self):
        car = copy.deepcopy(CAR)
        car["title"] = "6 סימנים שהפכתם לאמא שלכם"
        self.assertEqual([str(i.path) for i in g.gender_issues(car)], ["title"])

    def test_reader_is_required(self):
        self.assertEqual([str(i.path) for i in g.gender_issues({**CAR, "reader": None})], ["reader"])


if __name__ == "__main__":
    unittest.main()
