"""The entry may not state a number that its result file does not hold."""
import subprocess
import sys


def test_every_number_in_the_entry_matches_its_result_file():
    done = subprocess.run([sys.executable, "-m", "headstart.check_entry"], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "problems 0" in done.stdout
