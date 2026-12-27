import unittest
import pandas as pd
from forecast import FEATURES, data, features, backtest


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = data()
        cls.design = features(cls.rows)

    def test_no_target_or_future_data(self):
        changed = self.rows.copy()
        changed.loc[changed.day >= 254, "bikers"] += 10000
        for_day = lambda x: x.loc[x.day == 254, FEATURES]
        pd.testing.assert_frame_equal(for_day(self.design), for_day(features(changed)))

    def test_missing_hour_is_not_shifted(self):
        rows = self.rows.query("not (day == 299 and hr == 12)")
        noon = features(rows).query("day == 300 and hr == 12").iloc[0]
        self.assertTrue(pd.isna(noon.yesterday))
        self.assertEqual(noon.last_week, rows.query("day == 293 and hr == 12").bikers.item())

    def test_coverage(self):
        result = pd.concat(backtest(self.design))
        self.assertEqual(len(result), len(self.rows.query("day >= 254")))
        self.assertFalse(result.duplicated(["day","hr"]).any())
        self.assertEqual(result.window.nunique(), 4)
        self.assertTrue((result[["model","baseline"]] >= 0).all().all())


if __name__ == "__main__":
    unittest.main()
