"""The caption follows the slides Yarin edited when he presses Produce (scripts/caption_sync.py, 27 Dec 2026). Claude is never
called here: every test hands run() its answer."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import caption_sync as cs  # noqa: E402
import carousel_lib as lib  # noqa: E402
import gift_album as ga  # noqa: E402
import producer  # noqa: E402
import review_server as rs  # noqa: E402
import sticker_list as sl  # noqa: E402

ROOT = HERE.parent
SAY_NOTHING = lambda prompt: {"lines": []}  # noqa: E731


class Scratch(unittest.TestCase):
    """Everything the tests write goes to a temporary folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="caption-sync-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for target, name, value in ((cs, "EDITS", self.tmp / "edits.json"), (ga, "CARS", self.tmp / "ga"), (ga, "VERSIONS", self.tmp / "ga-v"),
                                    (sl, "CARS", self.tmp / "sl"), (sl, "VERSIONS", self.tmp / "sl-v"), (lib, "DRAFTS", self.tmp / "drafts"),
                                    (lib, "APPROVED", self.tmp / "approved"), (producer, "PRODUCTIONS", self.tmp / "productions.json")):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        log = mock.patch.object(lib, "log_voice_edits")
        self.voice = log.start()
        self.addCleanup(log.stop)
        self.tmp.joinpath("ga").mkdir()
        self.tmp.joinpath("sl").mkdir()

    def album(self):
        """The carousel of 27 Dec 2026 as it was before Yarin's edits."""
        car = {"id": "1-x", "product": "album", "title": "x", "topic_id": "x", "pictures": {}, "slides": [
            {"t": "coverPrints", "head": "7 תמונות של 2026\n==ששווה להוציא==\n==מהטלפון=="},
            {"t": "print", "num": 1, "head": "מי שתמיד מצלם\nסוף סוף בתמונה", "line": "רואים רק את האצבע"},
            {"t": "print", "num": 2, "head": "משהו\nשכבר לא קיים", "line": "הספה, השן"},
            {"t": "share", "head": "שלחו לאנשים\nשבתמונות", "line": "ותבקשו"}],
            "caption": "7 תמונות של 2026 ששווה להוציא מהטלפון 📸\n\nתפתחו את הגלריה\n1 מי שתמיד מצלם, סוף סוף בתמונה\n2 משהו שכבר לא קיים\nבסוף גם הוא בתמונה\n\nשלחו לאנשים שבתמונות 💌\n\n#אלבום #משפחה"}
        lib.write_json(ga.CARS / "1-x.json", car)
        return car

    def edit(self, **fields):
        r = ga.save("1-x", [{"field": k.replace("__", "."), "value": v} for k, v in fields.items()], render_png=False)
        self.assertNotIn("error", r)

    def caption(self):
        return ga.load("1-x")["caption"].split("\n")


class Noting(Scratch):
    def test_the_oldest_text_is_kept_and_a_line_break_is_no_change(self):
        cs.note("k", [("a", "אחד"), ("b", "שניים שלוש")])
        cs.note("k", [("a", "אמצע")])
        self.assertEqual(cs.edits_of("k", [("a", "סוף"), ("b", "שניים\nשלוש")]), {"a": ("אחד", "סוף")})
        self.assertEqual(cs.edits_of("k", [("a", "אחד")]), {})   # taken back

    def test_only_slide_texts_are_noted(self):
        self.album()
        self.edit(title="שם אחר", caption="כיתוב\n#x")
        self.assertFalse(cs.waiting("gift-album/1-x"))
        self.edit(slides__2__head="משהו\nשאנחנו רוצים לזכור")
        self.assertTrue(cs.waiting("gift-album/1-x"))

    def test_no_edit_means_no_claude_and_no_change(self):
        self.album()
        before = self.caption()
        self.assertIsNone(cs.run("gift-album/1-x", ask=mock.Mock(side_effect=AssertionError("not asked"))))
        self.assertEqual(self.caption(), before)


class Lines(Scratch):
    def test_a_repeated_line_gets_his_exact_words(self):
        self.album()
        self.edit(slides__0__head="7 תמונות מ2026\nששווה להוציא\nמהטלפון", slides__1__head="מי שתמיד מצלמת\nסוף סוף בתמונה", slides__2__head="משהו\nשאנחנו רוצים לזכור")
        r = cs.run("gift-album/1-x", ask=SAY_NOTHING)
        got = self.caption()
        self.assertEqual(got[0], "7 תמונות מ2026 ששווה להוציא מהטלפון 📸")
        self.assertEqual(got[3:5], ["1 מי שתמיד מצלמת, סוף סוף בתמונה", "2 משהו שאנחנו רוצים לזכור"])
        self.assertEqual(got[5:], ["בסוף גם הוא בתמונה", "", "שלחו לאנשים שבתמונות 💌", "", "#אלבום #משפחה"])
        self.assertEqual((len(r["changes"]), r["problem"]), (3, None))
        self.assertFalse(cs.waiting("gift-album/1-x"))
        self.assertTrue((ga.VERSIONS / "1-x" / "v2.json").exists())   # v1 is his save, v2 the caption's backup

    def test_claude_is_told_about_gender_and_fixes_the_line_in_other_words(self):
        self.album()
        self.edit(slides__1__head="מי שתמיד מצלמת\nסוף סוף בתמונה")
        asked = []

        def ask(prompt):
            asked.append(prompt)
            return {"lines": [{"n": 5, "text": "בסוף גם היא בתמונה"}]}
        cs.run("gift-album/1-x", ask=ask)
        self.assertEqual(self.caption()[5], "בסוף גם היא בתמונה")
        self.assertIn(lib.HEBREW_GENDER_RULES, asked[0])
        self.assertIn("מי שתמיד מצלם", asked[0])
        self.assertIn("מי שתמיד מצלמת", asked[0])

    def test_the_fixer_carries_the_gender_rules_too(self):
        import autofix
        v = {"id": "kid-1", "slides": [{"headline": "א", "body": "ב"}]}
        self.assertIn(lib.HEBREW_GENDER_RULES, autofix._prompt({}, v, []))

    def test_two_slides_that_said_the_same_are_left_to_claude(self):
        lines = ["1 אותו דבר"]
        texts = [("slides.1.head", "אחד חדש"), ("slides.2.head", "אותו דבר")]
        self.assertEqual(cs.repeat_lines(lines, set(), texts, {"slides.1.head": ("אותו דבר", "אחד חדש")}), {})

    def test_what_claude_may_change(self):
        lines = ["שורה 📸", "2 פריט", "#אבא #ספר", "https://x", ""]
        take = lambda n, t: cs._take({"lines": [{"n": n, "text": t}]}, lines, {3})  # noqa: E731
        self.assertEqual(take(0, "שורה אחרת"), {0: "שורה אחרת 📸"})      # its emoji stays
        self.assertEqual(take(1, "פריט אחר\nועוד"), {1: "2 פריט אחר ועוד"})   # its number stays, one line stays one line
        self.assertEqual(take(2, "#אמא #ספר"), {2: "#אמא #ספר"})
        for n, t in ((2, "אמא"), (2, "#אמא"), (3, "https://y"), (4, "x"), (9, "x"), (0, ""), ("0", "x")):
            self.assertEqual(take(n, t), {}, (n, t))


class WhenItFails(Scratch):
    def test_a_line_that_breaks_the_rules_is_asked_again_and_never_saved(self):
        self.album()
        self.edit(slides__1__head="מי שתמיד מצלמת\nסוף סוף בתמונה")
        asked = []

        def ask(prompt):
            asked.append(prompt)
            return {"lines": [{"n": 5, "text": "בסוף גם היא בתמונה."}]}   # no periods
        r = cs.run("gift-album/1-x", ask=ask)
        self.assertEqual(len(asked), cs.ROUNDS)
        self.assertIn("no periods", asked[1])
        self.assertEqual(self.caption()[3], "1 מי שתמיד מצלמת, סוף סוף בתמונה")   # his own words are in
        self.assertEqual(self.caption()[5], "בסוף גם הוא בתמונה")
        self.assertTrue(r["problem"])
        self.assertTrue(cs.waiting("gift-album/1-x"))   # the next Produce checks again

    def test_claude_out_of_reach(self):
        self.album()
        self.edit(slides__2__head="משהו\nשאנחנו רוצים לזכור")
        r = cs.run("gift-album/1-x", ask=mock.Mock(side_effect=RuntimeError("לא מחובר")))
        self.assertEqual((self.caption()[4], r["problem"]), ("2 משהו שאנחנו רוצים לזכור", "לא מחובר"))
        self.assertTrue(cs.waiting("gift-album/1-x"))

    def test_edits_made_while_claude_reads(self):
        self.album()
        self.edit(slides__2__head="משהו\nשאנחנו רוצים לזכור")

        def slide_again(prompt):
            self.edit(slides__2__head="משהו אחר לגמרי")
            return {"lines": []}
        cs.run("gift-album/1-x", ask=slide_again)
        self.assertEqual(ga.load("1-x")["slides"][2]["head"], "משהו אחר לגמרי")   # his slide is not written over
        cs.run("gift-album/1-x", ask=SAY_NOTHING)
        self.assertEqual(self.caption()[4], "2 משהו אחר לגמרי")

        self.edit(slides__2__head="ועוד פעם")

        def caption_by_hand(prompt):
            self.edit(caption="הכיתוב שלי\n#x")
            return {"lines": []}
        r = cs.run("gift-album/1-x", ask=caption_by_hand)
        self.assertEqual(self.caption(), ["הכיתוב שלי", "#x"])
        self.assertTrue(r["problem"])


class Stickers(Scratch):
    def test_an_edited_item_does_not_block_produce(self):
        key = "2026-12-30-b"
        shutil.copy2(ROOT / "sticker-list" / "2026-12" / "carousels" / f"{key}.json", sl.CARS / f"{key}.json")
        r = sl.save(key, [{"field": "items.3.line", "value": "נסדר ביחד, כל אחת ערימה"}], render_png=False)
        self.assertEqual((r["valid"], r["errors"]), (True, []))
        self.assertTrue([i for i in sl.lint(sl.load(key), key) if i.level == "ERROR"])   # the saved caption is still the old one
        cs.run(f"{sl.ID}/{key}", ask=SAY_NOTHING)
        self.assertIn("4 נסדר ביחד, כל אחת ערימה", sl.load(key)["caption"].split("\n"))
        self.assertEqual([i for i in sl.lint(sl.load(key), key) if i.level == "ERROR"], [])


class Kids(Scratch):
    KEY = "2026-12-29/kid-1"

    def setUp(self):
        super().setUp()
        (lib.DRAFTS / "2026-12-29").mkdir(parents=True)
        shutil.copy2(ROOT / "drafts" / "2026-12-29" / "pack.json", lib.DRAFTS / "2026-12-29" / "pack.json")
        self.old = cs.car_of(self.KEY).v

    def save_slide(self, n, field, value):
        r = rs.save("2026-12-29", [{"option": "kid-1", "field": field, "slide": n, "value": value}], drafts=lib.DRAFTS,
                    history_path=self.tmp / "h.json", edits_log=self.tmp / "v.jsonl")
        self.assertEqual(r.get("changed"), 1, r)

    def test_the_caption_and_the_posted_text_follow_and_the_cta_stays(self):
        body = self.old["slides"][2]["body"]
        self.save_slide(3, "body", body.replace("לבית שלה", "לבית שלו").replace("החדר שלה", "החדר שלו").replace("הבית שלה", "הבית שלו"))
        lines = self.old["caption"].split("\n")
        answer = {"lines": [{"n": 1, "text": lines[1].replace("אמא שלה", "אמא שלו")}, {"n": len(lines) - 1, "text": "משהו אחר"}]}
        r = cs.run(self.KEY, ask=lambda prompt: answer)
        v = cs.car_of(self.KEY).v
        self.assertEqual((r["problem"], len(r["changes"])), (None, 1))
        self.assertIn("אמא שלו", v["caption"])
        self.assertEqual(lib.lines_of(v["caption"])[-1], lib.collapse(v["cta"]))
        self.assertIn("אמא שלו", v["post_text"]["caption"])   # the text Postiz gets
        self.assertEqual(lib.post_text_issues("p", v), [])

    def test_who_speaks_is_told(self):
        self.assertIn("feminine: אני רוצה", cs.car_of(self.KEY).brief())
        self.assertIn("the mother (feminine singular", cs.car_of(self.KEY).brief())

    def test_the_facebook_post_of_a_finished_run_follows(self):
        fb = lib.fb_post_path(lib.APPROVED / "2026-12-29-kid-1")
        fb.parent.mkdir(parents=True)
        fb.write_text("שורה ראשונה 🏠\nתדברי עם אמא שלה\nלהכנת הספר 👇\n" + lib.fb_link() + "\n", encoding="utf-8")
        self.save_slide(4, "body", self.old["slides"][3]["body"].replace("אמא שלה", "אמא שלו"))
        n = len(self.old["caption"].split("\n"))
        cs.run(self.KEY, ask=lambda prompt: {"lines": [{"n": n + 1, "text": "תדברי עם אמא שלו"}, {"n": n + 3, "text": "https://x"}]})
        self.assertEqual(fb.read_text(encoding="utf-8").split("\n")[1:4], ["תדברי עם אמא שלו", "להכנת הספר 👇", lib.fb_link()])
        self.assertEqual(len(list(fb.parent.glob("before-*.txt"))), 1)


class Produce(Scratch):
    def test_produce_updates_the_caption_before_it_builds(self):
        self.album()
        self.edit(slides__2__head="משהו\nשאנחנו רוצים לזכור")
        seen = {}

        def build(cid, update, sh=None):
            seen["caption"] = ga.load(cid)["caption"]
            return self.tmp / "run"
        with mock.patch("autofix.claude_json", return_value={"lines": []}), mock.patch.object(ga, "produce", side_effect=build):
            producer._work("gift-album/1-x", {"kind": "album", "id": "1-x"}, "start")
        rec = producer.get("gift-album/1-x")
        self.assertIn("2 משהו שאנחנו רוצים לזכור", seen["caption"])
        self.assertEqual((rec["status"], len(rec["caption_sync"]["changes"])), ("done", 1))

    def test_a_carousel_without_edits_goes_straight_on(self):
        self.album()
        with mock.patch("autofix.claude_json", side_effect=AssertionError("not asked")), mock.patch.object(ga, "produce", return_value=self.tmp / "run"):
            producer._work("gift-album/1-x", {"kind": "album", "id": "1-x"}, "start")
        self.assertEqual(producer.get("gift-album/1-x")["status"], "done")

    def test_a_kind_that_is_not_made_any_more_has_no_caption_to_follow(self):
        self.assertIsNone(cs.car_of("test-2026-11/2026-11-12-a"))
        self.assertIsNone(cs.car_of("2026-10-19/reco-2"))


if __name__ == "__main__":
    unittest.main()
