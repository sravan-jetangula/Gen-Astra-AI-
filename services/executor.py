"""Docker-isolated code execution. No host-process fallback is permitted."""
from __future__ import annotations
import os, re, shutil, subprocess, tempfile
from pathlib import Path
from typing import Dict

SUPPORTED = {"python", "java", "c", "cpp", "c++", "javascript", "js"}
MAX_CODE_BYTES, MAX_INPUT_BYTES, MAX_OUTPUT_BYTES = 65536, 16384, 10000
IMAGE = os.getenv("GENASTRA_SANDBOX_IMAGE", "gen-astra-sandbox:latest")

class CodeExecutor:
    """Execute snippets in ephemeral resource-limited Docker containers."""
    def __init__(self, timeout: int = 5):
        self.timeout = max(1, min(int(timeout), 15))
        self.max_output_size = MAX_OUTPUT_BYTES

    def _failure(self, message: str, returncode: int = -1) -> Dict:
        return {"success": False, "output": "", "error": message[:MAX_OUTPUT_BYTES],
                "returncode": returncode, "sandbox": "docker"}

    def run(self, code: str, language: str, user_input: str = "") -> Dict:
        language = (language or "").strip().lower()
        language = {"c++": "cpp", "js": "javascript"}.get(language, language)
        if language not in SUPPORTED:
            return self._failure(f"Unsupported language: {language}")
        if not isinstance(code, str) or not code.strip():
            return self._failure("Please provide non-empty source code.")
        if len(code.encode("utf-8")) > MAX_CODE_BYTES:
            return self._failure("Source code exceeds the 64 KB limit.")
        if len((user_input or "").encode("utf-8")) > MAX_INPUT_BYTES:
            return self._failure("Program input exceeds the 16 KB limit.")
        if not shutil.which("docker"):
            return self._failure("Secure execution is unavailable: Docker CLI is not installed. Code was not executed on the application host.")

        with tempfile.TemporaryDirectory(prefix="genastra-") as temp_dir:
            source = self._write_source(Path(temp_dir), code, language)
            if not source:
                return self._failure("Java source must declare a public class.")
            command = self._command(language, source)
            docker_cmd = [
                "docker", "run", "--rm", "-i", "--network", "none",
                "--memory", "128m", "--memory-swap", "128m", "--cpus", "0.5",
                "--pids-limit", "64", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", "--user", "65534:65534",
                "--tmpfs", "/tmp:rw,nosuid,nodev,size=32m",
                "--mount", f"type=bind,src={temp_dir},dst=/workspace,readonly",
                "--workdir", "/tmp", IMAGE, *command
            ]
            try:
                result = subprocess.run(docker_cmd, input=user_input or "", capture_output=True,
                    text=True, timeout=self.timeout, check=False,
                    env={key: value for key, value in os.environ.items()
                         if key.upper() in {"PATH", "HOME", "USERPROFILE", "SYSTEMROOT",
                                            "WINDIR", "TEMP", "TMP", "DOCKER_CONFIG",
                                            "DOCKER_HOST", "DOCKER_CONTEXT"}})
                return {"success": result.returncode == 0,
                    "output": (result.stdout or "")[:MAX_OUTPUT_BYTES],
                    "error": (result.stderr or "")[:MAX_OUTPUT_BYTES],
                    "returncode": result.returncode, "sandbox": "docker"}
            except subprocess.TimeoutExpired:
                return self._failure(f"Execution timed out after {self.timeout} seconds.")
            except OSError:
                return self._failure("Docker could not be started. Check daemon availability.")

    def _write_source(self, directory: Path, code: str, language: str):
        if language == "java":
            match = re.search(r"\bpublic\s+class\s+([A-Za-z_$][\w$]*)", code)
            if not match:
                return None
            filename = match.group(1) + ".java"
        else:
            filename = {"python": "main.py", "javascript": "main.js",
                        "c": "main.c", "cpp": "main.cpp"}[language]
        path = directory / filename
        path.write_text(code, encoding="utf-8")
        path.chmod(0o644)
        return filename

    def _command(self, language: str, source: str):
        if language == "python": return ["python", "-I", f"/workspace/{source}"]
        if language == "javascript": return ["node", f"/workspace/{source}"]
        if language == "java": return ["sh", "-lc", f"javac -d /tmp /workspace/{source} && java -cp /tmp {source[:-5]}"]
        if language == "c": return ["sh", "-lc", f"gcc -std=c11 -O2 /workspace/{source} -o /tmp/program && /tmp/program"]
        return ["sh", "-lc", f"g++ -std=c++17 -O2 /workspace/{source} -o /tmp/program && /tmp/program"]

    def execute(self, code: str, language: str, user_input: str = "") -> Dict:
        return self.run(code, language, user_input)

_executor = None
def get_executor() -> CodeExecutor:
    global _executor
    if _executor is None: _executor = CodeExecutor()
    return _executor
