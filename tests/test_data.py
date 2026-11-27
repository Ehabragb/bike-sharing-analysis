from datetime import date
import unittest

from bike_dashboard.data import filter_data, load_hourly_dataset


class FilterDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_hourly_dataset()

    def test_filters_by_year_and_temperature_range(self):
        result = filter_data(
            self.data,
            years=[2011],
            temp_range_c=(0, 20),
        )

        self.assertTrue((result["year"] == 2011).all())
        self.assertTrue(result["temp_c"].between(0, 20).all())
        self.assertLess(len(result), len(self.data))

    def test_date_range_includes_both_endpoints(self):
        result = filter_data(
            self.data,
            date_range=(date(2011, 1, 1), date(2011, 1, 2)),
        )

        self.assertEqual(
            sorted(result["dteday"].dt.date.unique().tolist()),
            [date(2011, 1, 1), date(2011, 1, 2)],
        )

    def test_hour_filter_requires_hourly_data(self):
        with self.assertRaisesRegex(ValueError, "hourly data"):
            filter_data(self.data.drop(columns="hr"), hour_range=(8, 10))

    def test_hourly_dataset_has_expected_hour_column_and_range(self):
        self.assertIn("hr", self.data.columns)
        self.assertEqual(set(self.data["hr"].unique()), set(range(24)))


if __name__ == "__main__":
    unittest.main()
