"""Run with unittest discovery from the directory containing pyproject.toml."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .end_to_end import read_schedule
else:
    from end_to_end import read_schedule

from tradeoff.system.controller import Controller

ROOT = Path(__file__).resolve().parents[2]


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)

    def test_reference_schedules(self):
        for policy in ("FIFO", "KJD1", "KJD2", "UJD1", "UJD2"):
            with self.subTest(policy=policy):
                config = policy + ("_c10" if policy == "FIFO" else "_e0.5")
                fixture = f"{policy}_t1.txt"
                result = self.out / fixture
                Controller(
                    startup_duration=1,
                    model_config_file=str(ROOT / "model_config" / f"{config}.txt"),
                    jobs_file=str(ROOT / "tests/job_sets" / fixture),
                    results_file=str(result),
                ).control_loop()
                expected = read_schedule(ROOT / "tests/expected" / fixture)
                self.assertEqual(read_schedule(result), expected)

    def test_cli_with_separate_output_directory(self):
        target = self.out / "new results"
        subprocess.run(
            [sys.executable, "-m", "tradeoff.run", "FIFO_c10", "js2", "1",
             "--output-dir", str(target)], cwd=ROOT, check=True,
        )
        self.assertEqual(
            read_schedule(target / "FIFO_c10_js2.txt"),
            read_schedule(ROOT / "result_data/FIFO_c10_js2.txt"),
        )

    def test_idle_gap_and_distinct_job_ids(self):
        jobs = self.out / "jobs.txt"
        jobs.write_text("01,1,2\n1,20,2\n", encoding="utf-8")
        result = self.out / "delays.txt"
        Controller(1, str(ROOT / "model_config/FIFO_c10.txt"), str(jobs),
                   str(result)).control_loop()
        _, delays = read_schedule(result)
        self.assertEqual(delays, {"01": 1, "1": 0})

    def test_duplicate_job_cannot_hide_a_missing_job(self):
        result = self.out / "invalid.txt"
        result.write_text("cost: 3\n01,0\n01,1", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read_schedule(result)


if __name__ == "__main__":
    unittest.main()
