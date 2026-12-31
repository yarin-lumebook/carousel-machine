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

    def test_one_reader_in_a_plural_carousel_fails(self):
        for line in ("זוכר שאת חייבת לו 20 שקל", "זוכר שאתה חייב לו 20 שקל"):
            car = {"reader": "all", "title": "מי זה מי", "caption": "", "slides": [{"t": "book", "head": "החבר מהיסודי", "line": line}]}
            self.assertEqual([str(i.path) for i in g.gender_issues(car)], ["slides.0.line"], line)
            car["slides"][0]["t"] = "page"   # a told story: the people in it talk to each other
            self.assertEqual(g.gender_issues(car), [])


class WordsFollowThePicture(unittest.TestCase):
    """Yarin, 30 Dec 2026: ״תיקח לדרך״ stood under a grandmother handing the bag to her granddaughter."""

    def car(self, words, hears="she", caption=""):
        return {"slides": [{"t": "dict", "head": words, "line": "הקופסה חוזרת", "img": "pic:p3"}], "caption": caption,
                "pictures": {"p3": {"what_he": "שקית לדרך", **({"hears": hears} if hears else {})}}}

    def levels(self, car):
        return [(i.level, str(i.path)) for i in g.picture_issues(car)]

    def test_the_form_follows_who_is_in_the_picture(self):
        self.assertEqual(self.levels(self.car("״תיקח לדרך״")), [("ERROR", "slides.0.head")])
        self.assertEqual(self.levels(self.car("״תיקחי\nלדרך״")), [])
        self.assertEqual(self.levels(self.car("״תיקח לדרך״", "he")), [])
        self.assertEqual(self.levels(self.car("״את זוכרת אותי?״", "he")), [("ERROR", "slides.0.head")])

    def test_a_picture_that_does_not_say_who_hears_it_is_a_warning(self):
        self.assertEqual(self.levels(self.car("״תיקח לדרך״", None)), [("WARN", "slides.0.head")])

    def test_words_that_fit_both_and_words_about_someone_pass(self):
        for words in ("״אכלת משהו?״", "״היא תחזור מחר״", "״ראית את המחברת?״", "תיקח לדרך"):
            self.assertEqual(self.levels(self.car(words)), [], words)

    def test_each_half_has_its_own_picture(self):
        car = {"slides": [{"t": "split", "a": {"who": "אמא", "text": "״תתקשר״", "img": "pic:p1"}, "b": {"who": "חברה", "text": "״תתקשר״", "img": "pic:p2"}}],
               "pictures": {"p1": {"hears": "he"}, "p2": {"hears": "she"}}}
        self.assertEqual(self.levels(car), [("ERROR", "slides.0.b.text")])

    def test_the_caption_says_it_in_the_slides_form(self):
        self.assertEqual(self.levels(self.car("״תיקחי לדרך״", caption="״תיקח לדרך״ הקופסה חוזרת")), [("ERROR", "caption")])


if __name__ == "__main__":
    unittest.main()
