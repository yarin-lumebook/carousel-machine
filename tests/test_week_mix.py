"""The three products in one week (scripts/week_mix.py) and the gift book and album carousels (scripts/gift_album.py)."""
import copy
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import caption_sync  # noqa: E402
import gift_album as ga  # noqa: E402
import week_mix as wm  # noqa: E402

G = [f"gift-album/{n}" for n in range(1, 13)]
K = ["2026-12-08/kid-1", "2026-12-08/kid-2", "2026-12-15/kid-1"]
PLAN = {"id": "mix-2027-01", "title_he": "x", "days": [
    {"date": "2027-01-03", "product": "kid", "time": "18:30", "options": K[:2]},
    {"date": "2027-01-04", "product": "gift", "time": "18:30", "options": G[:3]},
    {"date": "2027-01-06", "product": "gift", "time": "18:30", "options": G[3:5]},
    {"date": "2027-01-07", "product": "kid", "time": "18:30", "options": K[2:]},
    {"date": "2027-01-11", "product": "gift", "time": "18:30", "options": []}]}


def lay(runs=None, marks=None, today="2027-01-01", plan=PLAN):
    with mock.patch.object(wm, "_until", side_effect=lambda k: "2027-01-05" if k == G[2] else None):
        days, shelf = wm.layout(plan, runs=runs or {}, marks=marks or {}, today=today)
    return {d["date"]: d for d in days}, shelf


class Layout(unittest.TestCase):
    def test_an_open_month_is_the_plan(self):
        days, shelf = lay()
        self.assertEqual([d["options"] for d in days.values()], [d["options"] for d in PLAN["days"]])
        self.assertEqual(shelf, [])

    def test_what_was_not_picked_moves_to_the_next_day_of_its_product(self):
        days, _ = lay(runs={G[0]: {"plan_date": "2027-01-04"}})
        self.assertEqual(days["2027-01-04"]["options"], [G[0]])
        self.assertEqual(days["2027-01-06"]["options"], G[3:5] + [G[1]])   # G[2]'s season is over on that day
        self.assertEqual(days["2027-01-06"]["moved"], {G[1]: "2027-01-04"})

    def test_a_weak_grade_does_not_move(self):
        days, _ = lay(runs={G[0]: {"plan_date": "2027-01-04"}}, marks={G[1]: {"score": 2}})
        self.assertEqual(days["2027-01-06"]["options"], G[3:5])

    def test_a_filled_kid_topic_does_not_come_back(self):
        days, _ = lay(runs={K[0]: {"plan_date": "2027-01-03"}})
        self.assertEqual(days["2027-01-07"]["options"], K[2:])

    def test_a_day_that_passed_hands_its_options_on(self):
        days, _ = lay(today="2027-01-05")
        self.assertEqual(days["2027-01-04"]["options"], [])
        self.assertEqual(days["2027-01-06"]["options"], G[3:5] + G[:2])

    def test_no_option_twice_and_no_more_than_the_limit(self):
        plan = copy.deepcopy(PLAN)
        plan["days"][1]["options"] = G
        days, shelf = lay(plan=plan | {"days": [d for d in plan["days"] if d["date"] != "2027-01-06"]}, today="2027-01-05")
        self.assertEqual(len(days["2027-01-11"]["options"]), wm.MAX_OPTIONS)
        seen = [k for d in days.values() for k in d["options"]] + shelf
        self.assertEqual(len(seen), len(set(seen)))


class RealPlans(unittest.TestCase):
    def test_every_month(self):
        for i in wm.ids():
            plan, seen = wm.load(i), []
            for d in plan["days"]:
                self.assertTrue(all(wm.product_of(k) == d["product"] for k in d["options"]), d["date"])
                self.assertIn(dt.date.fromisoformat(d["date"]).weekday(), wm.WEEK)
                seen += d["options"]
            self.assertEqual(len(seen), len(set(seen)), i)
            self.assertFalse([k for k in seen if not k.startswith("gift-album/") and k not in wm._originals([k])], i)

    def test_a_full_week_is_40_40_20(self):
        week = list(wm.WEEK.values())
        self.assertEqual((week.count("kid"), week.count("gift"), week.count("album")), (2, 2, 1))


class GiftAlbum(unittest.TestCase):
    def test_every_carousel_passes_its_check(self):
        for k in ga.keys():
            car = ga.load(k)
            self.assertEqual([f"{i.path}: {i.message}" for i in ga.lint(car, k) if i.level == "ERROR"], [], k)
            self.assertLessEqual(len(car["slides"]), 10, k)
            self.assertIn(car["product"], ("gift", "album"), k)

    def test_the_check_catches_the_house_rules(self):
        base = ga.load(ga.keys()[0])
        for bad in ("מתנה מעולה.", "קוד הנחה", "נוצר ב AI", "רק 99 ש״ח", "סבתא - מלכה"):
            car = copy.deepcopy(base)
            car["slides"][1]["line" if "line" in car["slides"][1] else "head"] = bad
            self.assertTrue([i for i in ga.lint(car, "x") if i.level == "ERROR"], bad)

    def test_missing_pictures_stop_the_production(self):
        key = next(k for k in ga.keys() if ga.load(k).get("pictures"))
        with tempfile.TemporaryDirectory() as t, mock.patch.object(ga, "PICS", Path(t)):
            with self.assertRaises(ga.NeedsPictures):
                ga.produce(key, lambda **kw: None)

    def test_words_first_and_no_picture_before_the_pick(self):
        """Yarin, 26 Dec 2026: the gift books and albums first give the text, like the kids' books."""
        key = next(k for k in ga.keys() if ga.load(k).get("pictures"))
        with tempfile.TemporaryDirectory() as t, mock.patch.object(ga, "PICS", Path(t)), mock.patch.object(ga, "SHEETS", Path(t) / "sheets"):
            it = ga.item(key)
            self.assertTrue(it["text_only"])
            self.assertEqual((it["images"], it["thumb"], it["render_problems"]), ([], "", []))
            self.assertEqual(len(it["cards"]), len(it["rows"]))
            with mock.patch.object(ga, "picked", return_value=[]):
                with self.assertRaises(SystemExit):
                    ga.plan_sheets([key])
                self.assertEqual(ga.plan_sheets(), [])
            with mock.patch.object(ga, "picked", return_value=[key]):
                self.assertTrue(ga.plan_sheets())
                self.assertEqual(ga.plan_sheets(), [])   # not planned twice

    def test_every_open_gift_and_album_day_has_options(self):
        plan = wm.load("mix-2027-01")
        short = [d["date"] for d in plan["days"] if d["product"] != "kid" and d["date"] >= "2027-01-01" and len(d["options"]) < 5]
        self.assertEqual(short, [])

    def test_an_edit_keeps_the_yellow_highlight(self):
        key = next(k for k in ga.keys() if "==" in ga.load(k)["slides"][0].get("head", ""))
        shown = next(v for r in ga.item(key)["rows"] for p, _, v in r["fields"] if p == "slides.0.head")
        self.assertNotIn("==", shown)
        with tempfile.TemporaryDirectory() as t, mock.patch.object(ga, "CARS", Path(t)), mock.patch.object(ga, "VERSIONS", Path(t) / "v"), \
                mock.patch.object(ga.lib, "log_voice_edits") as log, mock.patch.object(caption_sync, "EDITS", Path(t) / "edits.json"):
            car = json.loads((HERE.parent / "gift-album" / "carousels" / f"{key}.json").read_text(encoding="utf-8"))
            (Path(t) / f"{key}.json").write_text(json.dumps(car, ensure_ascii=False), encoding="utf-8")
            r = ga.save(key, [{"field": "slides.0.head", "value": shown + " כן"}], render_png=False)
            self.assertEqual((r["changed"], log.call_count), (1, 1), r)
            self.assertIn("==", ga.load(key)["slides"][0]["head"])
            self.assertIn("error", ga.save(key, [{"field": "slides.0.t", "value": "x"}], render_png=False))


class Repeats(unittest.TestCase):
    """No idea twice (Yarin, 29 Dec 2026), unless the file says what is new this time."""
    def found(self, ideas, runs=None):
        with mock.patch.object(wm, "idea_of", side_effect=lambda k: ideas.get(k, (k, None))), mock.patch.object(wm, "_until", return_value=None), \
                mock.patch.object(wm.grades, "load", return_value={"grades": {}}):
            return [(k, o) for k, _, _, o in wm.repeats(PLAN, runs=runs or {}, today="2027-01-01")]

    def test_a_topic_that_went_up_is_reported(self):
        self.assertEqual(self.found({G[0]: ("mom", None), "old/1": ("mom", None)}, {"old/1": {"status": "done"}}), [(G[0], "old/1")])

    def test_a_new_take_is_allowed(self):
        self.assertEqual(self.found({G[0]: ("mom", "facts, not types"), "old/1": ("mom", None)}, {"old/1": {"status": "done"}}), [])

    def test_the_same_topic_twice_on_the_month(self):
        self.assertEqual(self.found({G[0]: ("mom", None), G[4]: ("mom", None)}), [(G[4], G[0])])

    def test_one_pack_shares_its_topic(self):
        self.assertEqual(self.found({K[0]: ("tooth", None), K[1]: ("tooth", None)}), [])


class KidsCover(unittest.TestCase):
    """The first slide of a kids carousel says it is about kids (Yarin, 29 Dec 2026)."""
    def test_words(self):
        for yes in ("6 משפטים שמרגיעים ילדים שמפחדים בלילה", "שאלות לילדים במקום איך היה", "בת 5 ועדיין קמה רטובה", "מה קורה בגן"):
            self.assertTrue(wm.lib.names_kids(yes), yes)
        for no in ("6 משפטים כשהם מפחדים בלילה", "4 קיצורי דרך לערב עייף", "תפסיקי להעיר אותה לפיפי"):
            self.assertFalse(wm.lib.names_kids(no), no)
        self.assertFalse(wm.lib.names_kids("אמא, אני מפחד"))
        self.assertTrue(wm.lib.names_kids("אמא, אני מפחד", child_speaks=True))
        self.assertTrue(wm.lib.names_kids("אני תכף חוזרת ובן 3 מחכה בדלת"))

    def test_the_sticker_check(self):
        sl = wm.sticker_list
        car = copy.deepcopy(sl.load("2027-01-10-a"))
        bad = lambda c: [i for i in sl.lint(c) if i.message == wm.lib.KIDS_COVER_MESSAGE]
        self.assertEqual(bad(car), [])
        car["cover"].update(line1="משחקים קטנים", line2="כשמחכים בתור")
        self.assertEqual(len(bad(car)), 1)
        car["date"] = "2026-12-14"   # an older date is no excuse while it has not been made (Yarin, 29 Dec 2026)
        self.assertEqual(len(bad(car)), 1)
        with mock.patch.object(sl, "_produced", return_value=True):   # what already went out keeps its cover
            self.assertEqual(bad(car), [])


if __name__ == "__main__":
    unittest.main()
