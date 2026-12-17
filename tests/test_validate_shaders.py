import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "validate_shaders.py"


class RequiredShaderCompiler(unittest.TestCase):
    def test_cli_fails_when_compiler_is_missing(self):
        with tempfile.TemporaryDirectory() as empty_path:
            result = subprocess.run(
                [sys.executable, str(SCRIPT)], env={**os.environ, "PATH": empty_path},
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("glslangValidator", result.stderr)
        self.assertIn("required", result.stderr)
        self.assertNotIn("[PASS]", result.stdout)

    def test_cli_fails_when_compiler_cannot_start(self):
        with tempfile.TemporaryDirectory() as tool_path:
            compiler = Path(tool_path) / "glslangValidator"
            compiler.write_text("#!/bin/sh\nexit 42\n", encoding="utf-8")
            compiler.chmod(0o755)
            result = subprocess.run(
                [sys.executable, str(SCRIPT)], env={**os.environ, "PATH": tool_path},
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("glslangValidator", result.stderr)
        self.assertIn("required", result.stderr)
        self.assertNotIn("[PASS]", result.stdout)


if __name__ == "__main__":
    unittest.main()
