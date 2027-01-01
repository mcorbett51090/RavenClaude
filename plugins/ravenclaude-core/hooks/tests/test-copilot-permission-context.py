"""Regression checks through the projected Copilot hook and installer entry points."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CORE = Path(__file__).resolve().parents[2]
REPO = CORE.parents[1]
ADAPTER = CORE / "hooks/copilot-hook-adapter.sh"
HOOK = CORE / "hooks/capability-orientation.sh"


class CopilotPermissionContext(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / ".git").mkdir()
        (self.root / ".ravenclaude").mkdir()
        (self.root / ".claude").mkdir()
        self.posture = self.root / ".ravenclaude/comfort-posture.yaml"
        self.cfg = self.root / ".github/copilot-instructions.md"
        self.subdir = self.root / "app"
        self.subdir.mkdir()

    def adapter(self, mode, cwd=None):
        cwd = cwd if cwd is not None else self.root
        run = subprocess.run(["bash", str(ADAPTER), mode, str(HOOK)],
                             input=json.dumps({"cwd": str(cwd), "sessionId": "cop-fixture"}),
                             capture_output=True, text=True, timeout=6, check=True)
        self.assertEqual(run.stderr, "")
        # json.loads rejects any second JSON value or plain-text suffix.
        parsed = json.loads(run.stdout)
        self.assertEqual(set(parsed), {"additionalContext"})
        return parsed["additionalContext"]

    def test_parent_and_child_adapters_emit_native_context(self):
        self.posture.write_text(
            "schema_version: 5\n"
            "categories:\n"
            "  shell_remote_mutate:\n"
            "    user: allow\n"
            "    project: deny\n"
        )
        for event in ("sessionstart", "subagentstart"):
            out = self.adapter(event)
            self.assertIn("Saved dashboard intent (not effective Copilot permissions)", out)
            self.assertIn("Dashboard DENY examples: push branch, merge PR", out)
            self.assertNotIn("Dashboard ALLOW examples: push branch", out)
            self.assertNotIn("Bash(gh", out)

    def test_child_from_nested_directory_reads_fresh_repo_dashboard(self):
        self.posture.write_text("web_access:\n  trusted: false\n")
        self.assertIn("may still need first-use approval", self.adapter("subagentstart", self.subdir))
        self.posture.write_text("web_access:\n  trusted: true\n")
        self.assertIn("for allowlisted hosts only", self.adapter("subagentstart", self.subdir))

    def test_missing_dashboard_does_not_authorize_or_import_claude_settings(self):
        (self.root / ".claude/settings.json").write_text(
            '{"permissions":{"allow":["Bash(gh pr merge:*)","SECRET_CLAUDE_RULE"]}}'
        )
        for event in ("sessionstart", "subagentstart"):
            out = self.adapter(event)
            self.assertIn("No saved project dashboard posture", out)
            self.assertIn("Do not infer permission", out)
            self.assertNotIn("VISIBLE PERMISSIONS", out)
            self.assertNotIn("SECRET_CLAUDE_RULE", out)

    def test_portable_projected_commands_work_after_copy_moved(self):
        initial = self.root / "customer A"
        vendored = initial / "vendored RavenClaude"
        hooks = "vendored RavenClaude/plugins/ravenclaude-core/hooks"
        for path in (
            "hooks/copilot-hook-adapter.sh", "hooks/capability-orientation.sh",
            "scripts/capability-orientation.py", "scripts/apply-comfort-posture.py",
        ):
            dest = vendored / "plugins/ravenclaude-core" / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(CORE / path, dest)
        config = subprocess.check_output(
            [sys.executable, str(REPO / "scripts/generate-copilot-hooks.py"),
             "--adapter", f"{hooks}/copilot-hook-adapter.sh",
             "--hooks-dir", hooks, "--cwd", "."],
            text=True,
        )
        moved = self.root / "different checkout"
        initial.rename(moved)
        for event in ("SessionStart", "SubagentStart"):
            entries = [x for x in json.loads(config)["hooks"][event]
                       if "capability-orientation.sh" in x["bash"]]
            self.assertEqual(len(entries), 1)
            entry = entries[0]
            self.assertEqual(entry["cwd"], ".")
            self.assertNotIn(str(initial), entry["bash"])
            run = subprocess.run(["bash", "-c", entry["bash"]], cwd=moved,
                                 input=json.dumps({"cwd": str(moved)}),
                                 capture_output=True, text=True, timeout=6, check=True)
            self.assertIn("RAVENCLAUDE GUARDRAILS", json.loads(run.stdout)["additionalContext"])

    def test_upgrade_installs_inline_instructions_without_clobber_or_repeat(self):
        s = (REPO / "scripts/ravenclaude").read_text()
        function = s[s.index("wire_copilot_instructions() {"):s.index("\ncmd_install() {")]
        self.cfg.parent.mkdir()
        existing = "# Existing repo rules\n\n<!-- RAVENCLAUDE-INSTRUCTIONS: managed pointer, safe to keep. -->\n"
        self.cfg.write_text(existing)
        command = "warn() { printf '%s\\n' \"$*\" >&2; }\n" + function
        command += '\nwire_copilot_instructions "$1" && wire_copilot_instructions "$1"\n'
        subprocess.run(["bash", "-c", command, "bash", str(self.root)],
                       env={**os.environ, "CORE": str(CORE), "MARKET": str(REPO)},
                       timeout=6, check=True)
        installed = self.cfg.read_text()
        self.assertTrue(installed.startswith(existing))
        self.assertEqual(installed.count("<!-- RAVENCLAUDE-COPILOT-PERMISSIONS -->"), 1)
        self.assertIn("recheck the repo's current saved", installed)
        self.assertNotIn(str(CORE), installed)


if __name__ == "__main__":
    unittest.main()
