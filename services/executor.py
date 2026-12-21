"""Docker-isolated execution with bounded I/O and fail-closed behavior.

This is suitable for a local single-host demo. Public multi-tenant execution
should run behind a dedicated sandbox service or disposable microVMs.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Dict, List


SUPPORTED = {"python", "java", "c", "cpp", "c++", "javascript", "js"}
MAX_CODE_BYTES = 65_536
MAX_INPUT_BYTES = 16_384
MAX_OUTPUT_BYTES = 10_000
IMAGE = os.getenv("GENASTRA_SANDBOX_IMAGE", "gen-astra-sandbox:latest")


class CodeExecutor:
    """Run untrusted snippets in short-lived, resource-limited containers."""

    def __init__(self, timeout: int = 5):
        self.timeout = max(1, min(int(timeout), 15))
        self.max_output_size = MAX_OUTPUT_BYTES

    def diagnostics(self) -> Dict:
        """Report sandbox readiness without executing user code."""
        if not shutil.which("docker"):
            return {"ready": False, "detail": "Docker CLI is not installed on the app host."}
        try:
            daemon = subprocess.run(
                ["docker", "info", "--format", "{{.ServerVersion}}"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                timeout=4, check=False, env=os.environ.copy(),
            )
        except (OSError, subprocess.TimeoutExpired):
            return {"ready": False, "detail": "Docker daemon did not respond."}
        if daemon.returncode != 0:
            return {"ready": False, "detail": "Docker CLI is installed, but the Docker daemon is unavailable."}
        try:
            image = subprocess.run(
                ["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                timeout=4, check=False, env=os.environ.copy(),
            )
        except (OSError, subprocess.TimeoutExpired):
            return {"ready": False, "detail": "Could not inspect the sandbox image."}
        if image.returncode != 0:
            return {"ready": False, "detail": f"Sandbox image '{IMAGE}' is missing. Build it with docker build -f Dockerfile.sandbox -t {IMAGE} ."}
        return {"ready": True, "detail": f"Docker {daemon.stdout.strip()} · sandbox image ready"}

    @staticmethod
    def _failure(message: str, returncode: int = -1) -> Dict:
        return {
            "success": False,
            "output": "",
            "error": str(message)[:MAX_OUTPUT_BYTES],
            "returncode": returncode,
            "sandbox": "docker",
        }

    @staticmethod
    def _reader(pipe, chunks: List[bytes]):
        size = 0
        try:
            while True:
                chunk = pipe.read(4096)
                if not chunk:
                    break
                remaining = MAX_OUTPUT_BYTES - size
                if remaining > 0:
                    kept = chunk[:remaining]
                    chunks.append(kept)
                    size += len(kept)
        finally:
            pipe.close()

    @staticmethod
    def _write_input(pipe, value: bytes):
        try:
            if value:
                pipe.write(value)
                pipe.flush()
        except (BrokenPipeError, OSError):
            pass
        finally:
            try:
                pipe.close()
            except OSError:
                pass

    @staticmethod
    def _stop_container(cid_file: Path):
        try:
            container_id = cid_file.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            return
        if not container_id:
            return
        for action in ("kill", "rm",):
            try:
                subprocess.run(
                    ["docker", action, "-f", container_id] if action == "rm"
                    else ["docker", action, container_id],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=3,
                    check=False,
                    env=os.environ.copy(),
                )
            except (OSError, subprocess.TimeoutExpired):
                pass

    def run(self, code: str, language: str, user_input: str = "") -> Dict:
        language = (language or "").strip().lower()
        language = {"c++": "cpp", "js": "javascript"}.get(language, language)
        if language not in {"python", "java", "c", "cpp", "javascript"}:
            return self._failure(f"Unsupported language: {language or 'not specified'}")
        if not isinstance(code, str) or not code.strip():
            return self._failure("Please provide non-empty source code.")
        if len(code.encode("utf-8")) > MAX_CODE_BYTES:
            return self._failure("Source code exceeds the 64 KB limit.")
        if not isinstance(user_input, str):
            return self._failure("Program input must be text.")
        if len(user_input.encode("utf-8")) > MAX_INPUT_BYTES:
            return self._failure("Program input exceeds the 16 KB limit.")
        if not shutil.which("docker"):
            return self._failure(
                "Secure execution is unavailable: Docker CLI is not installed. "
                "Code was not executed on the application host."
            )

        with tempfile.TemporaryDirectory(prefix="genastra-") as temp_dir:
            root = Path(temp_dir)
            source = self._write_source(root, code, language)
            if not source:
                return self._failure("Java source must declare a public class.")
            # Docker runs as uid 65534; the bind-mounted source directory must be traversable.
            try:
                root.chmod(0o755)
            except OSError:
                pass
            cid_file = root / "container.cid"
            docker_cmd = [
                "docker", "run", "--rm", "--init", "--pull=never",
                "--cidfile", str(cid_file), "-i",
                "--network", "none",
                "--memory", "128m", "--memory-swap", "128m",
                "--cpus", "0.5", "--pids-limit", "64",
                "--ulimit", "nofile=64:64",
                "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges",
                "--user", "65534:65534",
                "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=32m,uid=65534,gid=65534,mode=1777",
                "--env", "HOME=/tmp",
                "--mount", f"type=bind,src={temp_dir},dst=/workspace,readonly",
                "--workdir", "/tmp", IMAGE, *self._command(language, source),
            ]
            process = None
            stdout_chunks: List[bytes] = []
            stderr_chunks: List[bytes] = []
            threads = []
            try:
                process = subprocess.Popen(
                    docker_cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=os.environ.copy(),
                )
                threads = [
                    threading.Thread(target=self._reader, args=(process.stdout, stdout_chunks), daemon=True),
                    threading.Thread(target=self._reader, args=(process.stderr, stderr_chunks), daemon=True),
                    threading.Thread(
                        target=self._write_input,
                        args=(process.stdin, (user_input or "").encode("utf-8")),
                        daemon=True,
                    ),
                ]
                for thread in threads:
                    thread.start()
                returncode = process.wait(timeout=self.timeout)
                for thread in threads:
                    thread.join(timeout=1)
                stdout = b"".join(stdout_chunks).decode("utf-8", errors="replace")
                stderr = b"".join(stderr_chunks).decode("utf-8", errors="replace")
                if len(stdout_chunks) and sum(map(len, stdout_chunks)) >= MAX_OUTPUT_BYTES:
                    stdout += "\n[stdout truncated at 10 KB]"
                if sum(map(len, stderr_chunks)) >= MAX_OUTPUT_BYTES:
                    stderr += "\n[stderr truncated at 10 KB]"
                return {
                    "success": returncode == 0,
                    "output": stdout,
                    "error": stderr,
                    "returncode": returncode,
                    "sandbox": "docker",
                }
            except subprocess.TimeoutExpired:
                if process and process.poll() is None:
                    process.kill()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        pass
                self._stop_container(cid_file)
                return self._failure(f"Execution timed out after {self.timeout} seconds.")
            except OSError:
                if process and process.poll() is None:
                    process.kill()
                self._stop_container(cid_file)
                return self._failure("Docker could not be started. Check Docker Desktop and daemon availability.")
            finally:
                for thread in threads:
                    thread.join(timeout=0.2)

    @staticmethod
    def _write_source(directory: Path, code: str, language: str):
        if language == "java":
            match = re.search(r"\bpublic\s+class\s+([A-Za-z_$][\w$]*)", code)
            if not match:
                return None
            filename = match.group(1) + ".java"
        else:
            filename = {
                "python": "main.py",
                "javascript": "main.js",
                "c": "main.c",
                "cpp": "main.cpp",
            }[language]
        path = directory / filename
        path.write_text(code, encoding="utf-8")
        path.chmod(0o644)
        return filename

    @staticmethod
    def _command(language: str, source: str):
        if language == "python":
            return ["python", "-I", f"/workspace/{source}"]
        if language == "javascript":
            return ["node", f"/workspace/{source}"]
        if language == "java":
            return ["sh", "-lc", f"javac -d /tmp /workspace/{source} && java -cp /tmp {source[:-5]}"]
        if language == "c":
            return ["sh", "-lc", f"gcc -std=c11 -O2 /workspace/{source} -o /tmp/program && /tmp/program"]
        return ["sh", "-lc", f"g++ -std=c++17 -O2 /workspace/{source} -o /tmp/program && /tmp/program"]

    def execute(self, code: str, language: str, user_input: str = "") -> Dict:
        """Backward-compatible alias used by the Streamlit dashboard."""
        return self.run(code, language, user_input)


_executor = None


def get_executor() -> CodeExecutor:
    global _executor
    if _executor is None:
        _executor = CodeExecutor()
    return _executor
