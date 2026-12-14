import os
import tempfile
import unittest
from datetime import datetime, timedelta

import database
from habit_analysis import compute_summary_metrics, calculate_streaks


class TestCodeWhiz(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_DIR = self.temp_dir.name
        database.DB_PATH = os.path.join(self.temp_dir.name, "test_codewhiz.db")
        database.init_db()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_valid_session_entry_and_retrieval(self):
        ok, msg = database.add_session("2026-10-12", 90, "Python", "SQLite Basics", "Tested CRUD")
        self.assertTrue(ok)
        sessions = database.get_all_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["programming_language"], "Python")
        self.assertEqual(sessions[0]["duration_minutes"], 90)

    def test_reject_missing_fields_and_non_positive_duration(self):
        ok_zero, _ = database.add_session("2026-10-12", 0, "Python", "Loops")
        self.assertFalse(ok_zero)

        ok_neg, _ = database.add_session("2026-10-12", -25, "Python", "Loops")
        self.assertFalse(ok_neg)

        ok_empty_topic, _ = database.add_session("2026-10-12", 45, "Python", "   ")
        self.assertFalse(ok_empty_topic)

    def test_update_and_delete_session(self):
        database.add_session("2026-10-12", 60, "C++", "Arrays", "Initial note")
        session_id = database.get_all_sessions()[0]["session_id"]

        ok_upd, _ = database.update_session(session_id, "2026-10-12", 120, "C++", "Vectors & Maps", "Updated")
        self.assertTrue(ok_upd)
        updated = database.get_all_sessions()[0]
        self.assertEqual(updated["duration_minutes"], 120)
        self.assertEqual(updated["topic"], "Vectors & Maps")

        ok_del, _ = database.delete_session(session_id)
        self.assertTrue(ok_del)
        self.assertEqual(len(database.get_all_sessions()), 0)

    def test_habit_metrics_and_streaks(self):
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)
        database.add_session(today.strftime("%Y-%m-%d"), 60, "Python", "Topic A")
        database.add_session(yesterday.strftime("%Y-%m-%d"), 90, "Python", "Topic B")

        sessions = database.get_all_sessions()
        metrics = compute_summary_metrics(sessions, weekly_goal_minutes=300)
        self.assertEqual(metrics["total_minutes"], 150)
        self.assertEqual(metrics["active_days"], 2)
        self.assertEqual(metrics["current_streak"], 2)
        self.assertEqual(metrics["top_language"], "Python")


if __name__ == "__main__":
    unittest.main()
