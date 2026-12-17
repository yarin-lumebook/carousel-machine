"""The December 2026 format one_topic_mix (story-format.md section 9; Yarin, 30 Nov 2026: "a months worth of content for
december, 3 times a week, 5 different versions for each ... i want the cta to be save and nothing else"). The fixture is the
real 08 Dec 2026 pack."""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import carousel_lib as lib  # noqa: E402
import compose_slides  # noqa: E402
import story_lib  # noqa: E402
import validate_pack  # noqa: E402

PACK = json.loads((HERE / "fixtures" / "mix_pack.json").read_text(encoding="utf-8"))


def errors(pack):
    issues = validate_pack.pack_issues(pack, history=None) + lib.gender_balance_issues(pack)
    return [i for i in issues if i.level == "ERROR"]


def opt(pack, oid):
    return next(v for d in pack["directions"] for v in d["versions"] if v["id"] == oid)


class MixFormat(unittest.TestCase):
    def test_the_fixture_passes(self):
        self.assertEqual([str(e) for e in errors(PACK)], [])
        self.assertFalse(lib.daily_pair_applies(PACK))

    def test_each_direction_three_structures(self):
        pack = copy.deepcopy(PACK)
        opt(pack, "expert-2")["structure"] = opt(pack, "expert-1")["structure"]
        self.assertTrue(any("three different structures" in str(e) for e in errors(pack)))

    def test_informative_options_never_write_the_childs_letter(self):
        pack = copy.deepcopy(PACK)
        opt(pack, "expert-1")["structure"] = "letter"
        self.assertTrue(any("informative options use" in str(e) for e in errors(pack)))

    def test_brand_on_cta_is_required(self):
        pack = copy.deepcopy(PACK)
        opt(pack, "kid-1").pop("brand_on_cta")
        self.assertTrue(any("brand_on_cta" in str(e) for e in errors(pack)))

    def test_no_story_bridge_line(self):
        pack = copy.deepcopy(PACK)
        v = opt(pack, "kid-1")
        lines = v["caption"].split("\n")
        v["caption"] = "\n".join(lines[:-1] + [story_lib.BRIDGE_LINES[v["child_gender"]], lines[-1]])
        self.assertTrue(any("no story bridge line" in str(e) for e in errors(pack)))

    def test_a_free_kid_id_is_allowed(self):
        pack = copy.deepcopy(PACK)
        kid = next(d for d in pack["directions"] if d["id"] == "kid")
        kid["versions"][0]["id"] = "kid-4"
        kid["versions"].sort(key=lambda v: v["id"])
        for c in pack["hook_slate"]["kid"]:
            if c.get("used_by") == "kid-1":
                c["used_by"] = "kid-4"
        self.assertEqual([str(e) for e in errors(pack)], [])

    def test_the_save_slide_names_no_brand(self):
        # Yarin, 03 Dec 2026: "don't write our name on the last slide" (brand_on_cta drew it there from 30 Nov to 03 Dec)
        v = opt(PACK, "expert-1")
        last = len(v["slides"])
        html = compose_slides.story_slide_html(v, v["slides"][-1], "x.png", last, None)
        self.assertNotIn(lib.BRAND_HE, html)
        self.assertNotIn(lib.BRAND_HE, json.dumps([s.get("headline", "") + s.get("body", "") for s in v["slides"]], ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
