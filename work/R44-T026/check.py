"""
R44-T026 checker — exercise 38: np.fromiter with a generator.

Extracts the annotated solution from the generated markdown file
(100_Numpy_exercises_with_solutions.md), executes it via subprocess,
and asserts the expected results against the actual output.

Exits non-zero on any assertion failure or subprocess error.
"""

import subprocess
import sys
import re
import numpy as np
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Locate the published solution in the generated markdown
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
MD_FILE = REPO_ROOT / "100_Numpy_exercises_with_solutions.md"

assert MD_FILE.exists(), f"Generated markdown not found: {MD_FILE}"

md_text = MD_FILE.read_text(encoding="utf-8")

# Extract the code fence for exercise 38
pattern = re.compile(
    r"#### 38\. Consider a generator.*?```python\n(.*?)```",
    re.DOTALL,
)
match = pattern.search(md_text)
assert match, "Exercise 38 code block not found in the generated markdown."

published_code = match.group(1)

# ---------------------------------------------------------------------------
# 2. Run the published code as-is (prepend numpy import, capture stdout)
# ---------------------------------------------------------------------------
runner_code = "import numpy as np\n" + published_code

result = subprocess.run(
    [sys.executable, "-c", runner_code],
    capture_output=True,
    text=True,
)

if result.returncode != 0:
    print("FAIL — published code raised an error:")
    print(result.stderr)
    sys.exit(result.returncode)

actual_output = result.stdout.strip()
print("=== Actual output ===")
print(actual_output)
print("=====================")

# ---------------------------------------------------------------------------
# 3. Assert expected results
# ---------------------------------------------------------------------------
lines = actual_output.splitlines()

# Line 0: float array [0. 1. 2. ... 9.]
assert len(lines) >= 4, f"Expected at least 4 output lines, got {len(lines)}: {lines}"

np.testing.assert_array_equal(
    np.fromstring(lines[0].strip("[]"), sep=" "),
    np.arange(10, dtype=float),
    err_msg=f"Z values mismatch: {lines[0]}",
)

# Line 1: shape (10,)
assert lines[1].strip() == "(10,)", f"Shape mismatch: {lines[1]!r}"

# Line 2: exhausted generator → empty list
assert lines[2].strip() == "[]", f"Expected exhausted generator [], got: {lines[2]!r}"

# Line 3: integer array and dtype label
int_line = lines[3].strip()
assert int_line.startswith("[0 1 2 3 4 5 6 7 8 9]"), f"Integer array mismatch: {int_line!r}"
assert "int" in int_line, f"Expected int dtype in: {int_line!r}"

# ---------------------------------------------------------------------------
# 4. Deliberate wrong-result guard: ensure the array is NOT [1..10]
# ---------------------------------------------------------------------------
wrong = np.arange(1, 11, dtype=float)
actual_arr = np.fromstring(lines[0].strip("[]"), sep=" ")
assert not np.array_equal(actual_arr, wrong), (
    "FAIL — array matches the wrong result [1..10]."
)

# ---------------------------------------------------------------------------
# 5. Save evidence
# ---------------------------------------------------------------------------
import platform, json

evidence = {
    "python_version": sys.version,
    "numpy_version": np.__version__,
    "platform": platform.platform(),
    "source_file": str(MD_FILE),
    "published_code": published_code,
    "actual_output": actual_output,
    "assertions": [
        "Z == [0. 1. 2. 3. 4. 5. 6. 7. 8. 9.]  PASS",
        "Z.shape == (10,)                        PASS",
        "exhausted generator yields []           PASS",
        "integer variant produces [0..9] int64   PASS",
        "wrong-result guard ([1..10]) fired      PASS",
    ],
}

evidence_path = Path(__file__).parent / "evidence.json"
evidence_path.write_text(json.dumps(evidence, indent=2))
print(f"\nEvidence saved to {evidence_path}")
print("All assertions passed.")
