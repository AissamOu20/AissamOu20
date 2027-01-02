"""Run with python -m unittest discover -s scripts."""
from datetime import date
from unittest import TestCase
from unittest.mock import patch
from xml.etree import ElementTree
import activity


class ActivityTest(TestCase):
    def test_only_owned_public_nonfork_history(self):
        user = activity.USER
        repo = dict(owner=dict(login=user), private=False, fork=False,
                    size=1, language="Python", name="example")
        repos = [repo, dict(repo, private=True), dict(repo, fork=True),
                 dict(repo, owner=dict(login="other")), dict(repo, size=0)]
        commit = dict(author=dict(login=user), commit=dict(author=dict(date="2027-01-02T00:00:00Z")))
        with patch.object(activity, "pages", side_effect=[
                repos, [commit, dict(commit, author=None), dict(commit, author=dict(login="other"))]
        ]) as pages:
            history, languages = activity.collect()
            self.assertEqual(pages.call_count, 2)
            self.assertEqual(history, [["2027-01-02T00:00:00Z"]])
            self.assertEqual(languages, {"Python": 1})

    def test_window_and_streak(self):
        dates = ["2026-01-03", "2026-01-04", "2026-12-31", "2027-01-01",
                 "2027-01-01", "2027-01-02", "2027-01-03"]
        output = activity.render([[d+"T00:00:00Z" for d in dates]], {"C": 1}, date(2027, 1, 2))
        title = ElementTree.fromstring(output).find("{*}title").text
        self.assertEqual(title, "5 Commits, 4 Active days, 3 Best streak (days), 1 Repos")

    def test_empty_response_aborts(self):
        with patch.object(activity, "pages", return_value=[]):
            with self.assertRaises(ValueError):
                activity.collect()
