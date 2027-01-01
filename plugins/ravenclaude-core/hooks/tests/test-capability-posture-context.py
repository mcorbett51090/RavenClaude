"""Exercise the real capability hook entry point without launching an agent."""
import json
import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]


class PostureHook(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".claude").mkdir()
        (self.root / ".ravenclaude").mkdir()
        self.posture = self.root / ".ravenclaude" / "comfort-posture.yaml"

    def rules(self, layer, **rules):
        (self.root / ".claude" / layer).write_text(json.dumps({"permissions": rules}))

    def hook(self, event):
        entries = [x for m in MANIFEST[event] for x in m["hooks"]
                   if "capability-orientation.sh" in x["command"]]
        self.assertEqual(len(entries), 1)
        # Execute the existing shell entry with the event argument from the manifest.
        argv = shlex.split(entries[0]["command"])
        idx = next(i for i, x in enumerate(argv) if "capability-orientation.sh" in x)
        args = argv[idx + 1:]
        run = subprocess.run(["/bin/bash", str(PLUGIN / "hooks" / "capability-orientation.sh"), *args],
                             cwd=self.root, env={**os.environ, "HOME": str(self.root),
                                                  "CLAUDE_PROJECT_DIR": str(self.root),
                                                  "CLAUDE_PLUGIN_ROOT": str(PLUGIN)},
                             input=json.dumps({"hook_event_name": event, "cwd": str(self.root)}),
                             capture_output=True, text=True, timeout=5, check=True)
        self.assertEqual(run.stderr, "")
        obj = json.loads(run.stdout)
        self.assertEqual(set(obj), {"hookSpecificOutput"})
        self.assertEqual(obj["hookSpecificOutput"]["hookEventName"], event)
        return obj["hookSpecificOutput"]["additionalContext"]

    def test_parent_prioritizes_guardrails_with_large_inventory(self):
        self.rules("settings.json", deny=[f"Bash(example-{i}:*)" for i in range(90)])
        out = self.hook("SessionStart")
        self.assertLess(out.index("RAVENCLAUDE GUARDRAILS"), out.index("PROJECT SURFACE"))
        self.assertIn("90 deny", out)
        self.assertIn("do not attempt or retry that action", out)

    def test_subagent_gets_deny_precedence_and_review_rule(self):
        self.rules("settings.json", deny=["Bash(git status:*)", "Bash(PRIVATE_TEST_COMMAND:*)"])
        self.rules("settings.local.json", allow=["Bash(git status:*)"], ask=["Edit(**)"])
        out = self.hook("SubagentStart")
        self.assertIn("2 deny, 1 ask", out)
        self.assertIn("shell_readonly (1 deny/0 ask)", out)
        self.assertIn("file_edit_project (0 deny/1 ask)", out)
        self.assertNotIn("PRIVATE_TEST_COMMAND", out)
        self.assertNotIn("DETECTED AUTHENTICATION", out)

    def test_dod_human_confirmation_and_web_without_secrets(self):
        content = ("definition_of_done:\n  cmd: private-command-DO-NOT-LEAK\n"
                   "  trusted: false\nweb_access:\n  trusted: false\n"
                   "workaround_exhaustion: block\n")
        self.posture.write_text(content)
        out = self.hook("SubagentStart")
        self.assertIn("first-run confirmation is human-only", out)
        self.assertIn("first-use approval", out)
        self.assertIn("distinct, authorized work", out)
        self.assertNotIn("private-command", out)
        self.assertEqual(self.posture.read_text(), content)
        self.assertEqual(list((self.root / ".ravenclaude").iterdir()), [self.posture])

    def test_next_spawn_reads_current_dashboard_values(self):
        self.posture.write_text("web_access:\n  trusted: false\n")
        self.assertIn("may still need first-use approval", self.hook("SubagentStart"))
        self.posture.write_text("web_access:\n  trusted: true\n")
        self.assertIn("for allowlisted hosts only", self.hook("SubagentStart"))

    def test_meaningful_blocked_action_names_without_raw_rules(self):
        self.rules("settings.json", deny=["Bash(gh pr merge:*)"], ask=["Bash(gh pr create:*)"])
        out = self.hook("SubagentStart")
        self.assertIn("Visible DENY examples: merge PR", out)
        self.assertIn("Visible ASK examples: open PR", out)
        self.assertNotIn("Bash(gh", out)

    def test_invalid_posture_does_not_stop_agent_or_claim_approval(self):
        self.posture.write_text("- not a mapping\n")
        out = self.hook("SubagentStart")
        self.assertIn("Do not infer approval", out)
        self.assertNotIn("configured as trusted", out)

    def test_oversized_and_linked_posture_are_not_read(self):
        self.posture.write_text("#" * 65537)
        self.assertIn("posture unavailable", self.hook("SubagentStart"))
        self.posture.unlink()
        target = self.root / "elsewhere.yaml"
        target.write_text("web_access:\n  trusted: true\n")
        self.posture.symlink_to(target)
        self.assertNotIn("first-use trust is configured", self.hook("SubagentStart"))

    def test_no_dashboard_does_not_claim_a_policy_changed(self):
        out = self.hook("SubagentStart")
        self.assertIn("Ask: pause for real approval", out)
        self.assertNotIn("matched dashboard categories", out.lower())
        self.assertNotIn("posture unavailable", out)


if __name__ == "__main__":
    unittest.main()
