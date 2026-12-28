"""Unit tests for config defaults and legacy-settings migration.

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


class DefaultSettingsTest(unittest.TestCase):
    def test_fresh_install_has_no_active_reminders(self):
        defaults = config.get_default_settings()
        self.assertEqual(defaults["reminders"], [])
        self.assertTrue(defaults["legacy_migrated"])

    def test_defaults_are_independent_copies(self):
        first = config.get_default_settings()
        first["reminders"].append({"id": "x"})
        self.assertEqual(config.get_default_settings()["reminders"], [])


class LegacyMigrationTest(unittest.TestCase):
    def test_legacy_eye_and_water_become_disabled_reminders(self):
        migrated = config.migrate_legacy_settings(
            {"eye_minutes": 20, "water_minutes": 45}
        )
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertEqual(by_id["legacy_eye"]["interval_minutes"], 20)
        self.assertEqual(by_id["legacy_water"]["interval_minutes"], 45)
        # Migrated reminders stay off until the user chooses.
        self.assertFalse(by_id["legacy_eye"]["enabled"])
        self.assertFalse(by_id["legacy_water"]["enabled"])
        self.assertTrue(migrated["pending_legacy_choice"])

    def test_legacy_intervals_are_clamped_to_safe_ranges(self):
        migrated = config.migrate_legacy_settings(
            {"eye_minutes": 9999, "water_minutes": 1}
        )
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertEqual(by_id["legacy_eye"]["interval_minutes"], 180)
        self.assertEqual(by_id["legacy_water"]["interval_minutes"], 15)

    def test_already_migrated_settings_are_left_alone(self):
        saved = {
            "legacy_migrated": True,
            "eye_minutes": 20,
            "reminders": [{"id": "mine", "title": "Mine", "enabled": True}],
        }
        migrated = config.migrate_legacy_settings(copy.deepcopy(saved))
        self.assertEqual([r["id"] for r in migrated["reminders"]], ["mine"])

    def test_migration_is_idempotent(self):
        once = config.migrate_legacy_settings({"eye_minutes": 30})
        twice = config.migrate_legacy_settings(copy.deepcopy(once))
        ids = [r["id"] for r in twice["reminders"]]
        self.assertEqual(ids.count("legacy_eye"), 1)

    def test_custom_reminders_are_preserved(self):
        migrated = config.migrate_legacy_settings({
            "custom_reminders": [
                {"id": "c1", "title": "Stand up", "due_timestamp": 123.0}
            ]
        })
        by_id = {r["id"]: r for r in migrated["reminders"]}
        self.assertEqual(by_id["c1"]["title"], "Stand up")
        self.assertTrue(by_id["c1"]["enabled"])


if __name__ == "__main__":
    unittest.main()
