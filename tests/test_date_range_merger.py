import io
import unittest
from datetime import date, timedelta

from date_range_merger import merge_ranges, read_ranges, render_csv


class DateRangeTests(unittest.TestCase):
    def test_overlapping_and_unsorted_ranges(self):
        ranges = [(date(2024, 1, 5), date(2024, 1, 8)), (date(2024, 1, 1), date(2024, 1, 3)), (date(2024, 1, 3), date(2024, 1, 6))]
        self.assertEqual(merge_ranges(ranges), [(date(2024, 1, 1), date(2024, 1, 8))])

    def test_adjacent_merge_can_be_disabled(self):
        ranges = [(date(2024, 1, 1), date(2024, 1, 2)), (date(2024, 1, 3), date(2024, 1, 4))]
        self.assertEqual(len(merge_ranges(ranges)), 1)
        self.assertEqual(len(merge_ranges(ranges, merge_adjacent=False)), 2)

    def test_duplicate_ranges_collapse(self):
        interval = (date(2024, 2, 1), date(2024, 2, 1))
        self.assertEqual(merge_ranges([interval, interval]), [interval])

    def test_reversed_range_rejected(self):
        with self.assertRaisesRegex(ValueError, "earlier"):
            merge_ranges([(date(2024, 2, 2), date(2024, 2, 1))])

    def test_maximum_date_can_be_merged_with_overlap(self):
        ranges = [(date.max - timedelta(days=1), date.max), (date.max, date.max)]
        self.assertEqual(merge_ranges(ranges), [(date.max - timedelta(days=1), date.max)])

    def test_csv_read_and_render(self):
        ranges = read_ranges(io.StringIO("start,end\n2024-01-01,2024-01-02\n"))
        self.assertEqual(render_csv(ranges), "start,end,inclusive_days\n2024-01-01,2024-01-02,2\n")

    def test_csv_dates_require_extended_calendar_form(self):
        for row in ("20240101,2024-01-02", "2024-W01-1,2024-01-02"):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "dates must use YYYY-MM-DD"):
                read_ranges(io.StringIO(row + "\n"))


if __name__ == "__main__":
    unittest.main()
