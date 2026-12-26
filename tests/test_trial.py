"""Exercise the optimization decision through its public command."""
from pathlib import Path
import subprocess
import sys
import unittest


TRIAL = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts/trial.py"


class TrialTests(unittest.TestCase):
    def decision(self, code, message, *, gap="18", ceiling="4", remaining="1", stop="clear", minimum=None):
        args = [sys.executable, TRIAL, "--gap", gap, "--ceiling", ceiling,
                "--remaining", remaining, "--stop", stop]
        if minimum is not None:
            args.extend(["--minimum", minimum])
        result = subprocess.run(args, text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn(message, result.stderr if code == 2 else result.stdout)

    def test_compare_each_trial_against_current_gap(self):
        self.decision(1, "STOP", minimum="5")
        self.decision(1, "STOP")
        self.decision(0, "TRIAL partial", ceiling="5", minimum="5")
        self.decision(0, "TRIAL full", ceiling="18")
        self.decision(0, "TRIAL full", gap="25.5", ceiling="28.4")
        self.decision(1, "STOP", ceiling="0")
        self.decision(1, "STOP", gap="18.000000000000001", ceiling="18")
        self.decision(1, "STOP", gap="0")

    def test_stop_and_budget_override_a_large_gain(self):
        self.decision(1, "STOP", ceiling="25", stop="fired")
        self.decision(1, "STOP", ceiling="25", remaining="0")
        self.decision(1, "MEASURE", ceiling="25", stop="unknown")
        self.decision(1, "MEASURE", ceiling="unknown")
        self.decision(1, "MEASURE", gap="unknown")
        self.decision(1, "MEASURE", minimum="unknown", ceiling="25")

    def test_invalid_inputs_cannot_authorize_a_trial(self):
        for inputs in (dict(gap="-1"), dict(ceiling="NaN"), dict(ceiling="Infinity"),
                       dict(minimum="0"), dict(remaining="-1"), dict(stop="typo")):
            with self.subTest(inputs=inputs):
                self.decision(2, "error:", **inputs)
