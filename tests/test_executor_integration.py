import os
import unittest

from services.executor import CodeExecutor


@unittest.skipUnless(
    os.getenv("GENASTRA_DOCKER_INTEGRATION") == "1",
    "Docker integration tests run in CI after building the sandbox image.",
)
class DockerSandboxIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.executor = CodeExecutor(timeout=8)

    def test_python_executes_in_sandbox(self):
        result = self.executor.run("print('sandbox-ok')", "python")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("sandbox-ok", result["output"])
        self.assertEqual(result["sandbox"], "docker")

    def test_c_compiler_can_write_to_sandbox_tmpfs(self):
        code = '#include <stdio.h>\nint main(void) { puts("compiled-ok"); return 0; }'
        result = self.executor.run(code, "c")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("compiled-ok", result["output"])

    def test_cpp_compiler_can_write_to_sandbox_tmpfs(self):
        code = '#include <iostream>\nint main() { std::cout << "cpp-ok"; return 0; }'
        result = self.executor.run(code, "cpp")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("cpp-ok", result["output"])

    def test_java_compiler_can_write_to_sandbox_tmpfs(self):
        code = 'public class Main { public static void main(String[] args) { System.out.println("java-ok"); } }'
        result = self.executor.run(code, "java")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("java-ok", result["output"])

    def test_javascript_executes_in_sandbox(self):
        result = self.executor.run("console.log('js-ok')", "javascript")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("js-ok", result["output"])

    def test_python_stdin_is_forwarded(self):
        result = self.executor.run("value = input(); print('input=' + value)", "python", "hello\n")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("input=hello", result["output"])

    def test_stdout_is_bounded(self):
        result = self.executor.run("print('x' * 200000)", "python")
        self.assertTrue(result["success"], result["error"])
        self.assertLessEqual(len(result["output"].encode("utf-8")), 10_050)

    def test_network_is_unavailable(self):
        code = (
            "import socket\n"
            "s=socket.socket()\n"
            "s.settimeout(1)\n"
            "try:\n"
            " s.connect(('1.1.1.1', 53))\n"
            " print('NETWORK_OPEN')\n"
            "except OSError:\n"
            " print('NETWORK_BLOCKED')\n"
            "finally:\n"
            " s.close()\n"
        )
        result = self.executor.run(code, "python")
        self.assertTrue(result["success"], result["error"])
        self.assertIn("NETWORK_BLOCKED", result["output"])
        self.assertNotIn("NETWORK_OPEN", result["output"])


if __name__ == "__main__":
    unittest.main()
