from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import report

RUN = {'updated_at': 'now', 'html_url': 'url'}
job = lambda name, conclusion='success': {'name': name, 'conclusion': conclusion}


class ReportTests(unittest.TestCase):
    def test_one_failed_platform_marks_only_that_client(self):
        got = report.results(RUN, [job('plan'), job('build (desktop, windows-x64, w)', 'failure'),
                                   job('publish (desktop)'), job('build (browser, browser, u)'), job('publish (browser)')])
        self.assertFalse(got['desktop']['ok'])
        self.assertTrue(got['browser']['ok'])
        self.assertNotIn('android', got)

    def test_cancelled_and_idle_runs_keep_the_old_status(self):
        self.assertEqual(report.results(RUN, [job('plan')]), {})
        self.assertEqual(report.results(RUN, [job('build (android, x86, u)', 'cancelled')]), {})

    def test_failed_plan_marks_everything(self):
        got = report.results(RUN, [job('plan', 'failure')])
        self.assertEqual([entry['ok'] for entry in got.values()], [False] * 3)
