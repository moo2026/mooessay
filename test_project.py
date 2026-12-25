import unittest

from collate import check_quotes, compare
from verify import rows


class ProjectTest(unittest.TestCase):
    def test_pages(self):
        entries = rows("pages.csv")
        self.assertEqual(sum(bool(r["主本PDF"] and r["备本PDF"]) for r in entries), 938)
        for volume, main, ref in [("6", 471, 471), ("7", 473, 469)]:
            group = [r for r in entries if r["集次"] == volume]
            for key, count in [("主本PDF", main), ("备本PDF", ref)]:
                self.assertEqual(sorted(int(r[key]) for r in group if r[key]),
                                 list(range(1, count + 1)))

    def test_titles(self):
        index = {(r["集次"], r["主本PDF"]): r for r in rows("pages.csv") if r["主本PDF"]}
        catalog = rows("catalog.csv")
        self.assertEqual(len({(r["卷次"], r["EPUB锚点"]) for r in catalog}), 206)
        for r in catalog:
            p = index[r["卷次"], r["PDF起页"]]
            self.assertEqual(p["备本PDF"], r["备本对应位置"])
            self.assertEqual(p["印刷页序"], r["印刷起页"].removeprefix("导言"))
        self.assertIn("错入", index["7", "431"]["备注"])

    def test_review(self):
        review = rows("review.csv")
        self.assertEqual(len(review), 36)
        self.assertEqual(sum(int(r["修改记录"]) for r in review), 786)
        self.assertEqual(sum(int(r["未自动定位"]) for r in review), 179)

    def test_quotes(self):
        self.assertEqual(list(check_quotes("「甲『乙』丙」")), [])
        self.assertTrue(list(check_quotes("「甲『乙」丙』")))
        self.assertTrue(list(check_quotes("「甲")))

    def test_alignment(self):
        changes = list(compare("甲乙丙丁错子丑寅卯", "甲乙丙丁正子丑寅卯"))
        self.assertEqual(changes, [("文字", 4, "错", "正")])
        self.assertEqual(len(list(compare("甲「乙」丙丁", "甲乙丙丁"))), 2)
