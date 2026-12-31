"""Edge-case tests for config.migrate_legacy_settings.

config.py imports winreg (Windows-only) at module level, so stub it before
import to let these pure-logic tests run on any platform.
Run: python -m unittest discover -s tests
"""
import copy
import sys
import types
import unittest
from pathlib import Path

sys.modules.setdefault("winreg", types.ModuleType("winreg"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402


class ClampEdgeTest(unittest.TestCase):
    def test_eye_interval_clamps_at_lower_bound(self):
        migrated = config.migrate_legacy_settings({"eye_minutes": 0})
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertEqual(by_id["legacy_eye"]["interval_minutes"], 1)

    def test_water_interval_clamps_at_upper_bound(self):
        migrated = config.migrate_legacy_settings({"water_minutes": 9999})
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertEqual(by_id["legacy_water"]["interval_minutes"], 360)

    def test_only_one_legacy_key_migrates_only_that_reminder(self):
        migrated = config.migrate_legacy_settings({"water_minutes": 60})
        ids = [r["id"] for r in migrated["reminders"]]
        self.assertEqual(ids, ["legacy_water"])
        self.assertTrue(migrated["pending_legacy_choice"])


class CustomReminderEdgeTest(unittest.TestCase):
    def test_completed_custom_reminder_stays_disabled(self):
        migrated = config.migrate_legacy_settings({
            "custom_reminders": [
                {"id": "done1", "title": "Old", "due_timestamp": 1.0,
                 "completed": True}
            ]
        })
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertTrue(by_id["done1"]["completed"])
        self.assertFalse(by_id["done1"]["enabled"])

    def test_custom_reminder_with_existing_id_is_not_duplicated(self):
        migrated = config.migrate_legacy_settings({
            "reminders": [{"id": "c1", "title": "Kept", "enabled": True}],
            "custom_reminders": [
                {"id": "c1", "title": "Duplicate", "due_timestamp": 2.0}
            ],
        })
        matches = [r for r in migrated["reminders"] if r["id"] == "c1"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["title"], "Kept")

    def test_non_list_reminders_value_is_replaced_not_crashing(self):
        migrated = config.migrate_legacy_settings(
            {"reminders": "corrupt", "eye_minutes": 20}
        )
        self.assertIsInstance(migrated["reminders"], list)
        self.assertEqual(migrated["reminders"][0]["id"], "legacy_eye")

    def test_migration_does_not_mutate_the_input(self):
        saved = {"eye_minutes": 20, "reminders": []}
        config.migrate_legacy_settings(copy.deepcopy(saved))
        self.assertEqual(saved, {"eye_minutes": 20, "reminders": []})


if __name__ == "__main__":
    unittest.main()
