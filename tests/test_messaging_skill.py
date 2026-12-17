"""Validate the installed Messaging skill offline without logging in or sending SMS."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class MessagingSkillTest(unittest.TestCase):
    def test_messaging_loads_its_own_production_bindings(self):
        skill = ROOT / "skills/specialized/messaging/byteplus-messaging"
        self.assertFalse((ROOT / "plugins/byteplus-messaging/.mcp.json").exists())
        result = subprocess.run(
            [sys.executable, "-E", "-B", "scripts/messaging_cli.py", "runtime-info"],
            cwd=skill, capture_output=True, check=True, text=True, timeout=15,
        )
        runtime = json.loads(result.stdout)["result"]
        self.assertEqual(runtime["environment"], "prod")
        self.assertEqual(runtime["credential_tool"], "bp")
        actions = runtime["actions"]
        self.assertTrue(all(action["configured"] for action in actions.values()))
        self.assertTrue(actions["ListSmsSendLogForAgent"]["read_only"])
        self.assertFalse(actions["SendSms"]["read_only"])
        self.assertFalse(actions["ApplyChannelTemplate"]["read_only"])
        self.assertEqual({action["version"] for action in actions.values()}, {"2026-01-01"})
