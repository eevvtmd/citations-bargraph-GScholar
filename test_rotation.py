import io
import unittest
from contextlib import redirect_stderr
from importlib import import_module
from unittest.mock import patch

import matplotlib

matplotlib.use('Agg')
chart = import_module('citations-bargraph-GScholar')


class RotationTest(unittest.TestCase):
    @patch.object(chart, 'get_citations_years')
    def test_tick_rotation_and_alignment(self, fetch):
        soup = chart.BeautifulSoup('<div id="gsc_prf_in">Example Author</div>', 'lxml')
        fetch.return_value = soup, [3, 5], [2020, 2021]
        cases = [
            ([], 90, 'center', 'top'),
            (['-r', '0'], 0, 'center', 'top'),
            (['-r', '180'], 180, 'center', 'top'),
            (['-r', '-90'], 270, 'center', 'top'),
            (['-r', '45'], 45, 'right', 'top'),
            (['-r', '135'], 135, 'right', 'bottom'),
            (['-r', '225'], 225, 'left', 'bottom'),
            (['--rotation', '-30.5'], 329.5, 'left', 'top'),
            (['--rotation=397.5'], 37.5, 'right', 'top'),
        ]
        with matplotlib.rc_context({'text.usetex': False, 'font.serif': ['DejaVu Serif']}):
            for args, angle, alignment, vertical in cases:
                with self.subTest(args=args), patch.object(chart.plt, 'savefig'), patch.object(chart.plt, 'clf'):
                    try:
                        chart.main([*args, 'example'])
                        labels = chart.plt.gca().get_xticklabels()
                        self.assertEqual(len(labels), 2)
                        for label in labels:
                            self.assertEqual(label.get_rotation(), angle)
                            self.assertEqual(label.get_ha(), alignment)
                            self.assertEqual(label.get_va(), vertical)
                            if alignment == 'center':
                                self.assertNotEqual(label.get_rotation_mode(), 'anchor')
                            else:
                                self.assertEqual(label.get_rotation_mode(), 'anchor')
                    finally:
                        chart.plt.close()

    @patch.object(chart, 'get_citations_years')
    def test_labels_stay_below_axis(self, fetch):
        soup = chart.BeautifulSoup('<div id="gsc_prf_in">Example Author</div>', 'lxml')
        fetch.return_value = soup, [3, 5], [2020, 2021]
        with matplotlib.rc_context({'text.usetex': False, 'font.serif': ['DejaVu Serif']}):
            for angle in range(0, 360, 15):
                with self.subTest(angle=angle), patch.object(chart.plt, 'savefig'), patch.object(chart.plt, 'clf'):
                    try:
                        chart.main(['-r', str(angle), 'example'])
                        fig, ax = chart.plt.gcf(), chart.plt.gca()
                        renderer = fig.canvas.get_renderer()
                        axis_y = ax.get_window_extent(renderer).y0
                        for label in ax.get_xticklabels():
                            self.assertLess(label.get_window_extent(renderer).y1, axis_y)
                    finally:
                        chart.plt.close()

    @patch.object(chart, 'get_citations_years')
    def test_invalid_rotation_exits_before_fetching(self, fetch):
        for value in ['', 'bad', 'nan', 'inf']:
            with self.subTest(value=value), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    chart.main(['--rotation', value, 'example'])
                self.assertEqual(error.exception.code, 2)
        fetch.assert_not_called()
