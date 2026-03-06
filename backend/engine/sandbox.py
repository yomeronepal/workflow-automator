from __future__ import annotations

import json
import subprocess
import sys
import textwrap
import time

from models.schemas import ExecutionStatus, NodeExecutionResult

RUNNER_SCRIPT = textwrap.dedent("""\
    import json, sys

    def main():
        raw = sys.stdin.read()
        inputs = json.loads(raw)
        user_code = inputs.pop("__code__")
        namespace = {}
        exec(user_code, namespace)
        execute_fn = namespace.get("execute")
        if not execute_fn:
            print(json.dumps({"error": "No execute() function defined"}))
            sys.exit(1)
        result = execute_fn(inputs)
        print(json.dumps(result))

    main()
""")


class SandboxExecutor:
    """Runs user Python code in an isolated subprocess.

    Each call spawns a child process with a strict timeout.
    User code must define an execute(inputs) function that
    returns a JSON-serializable dict.

    Args:
        timeout: Max seconds before the subprocess is killed.
    """

    def __init__(self, timeout: int = 5) -> None:
        self.timeout = timeout

    def _build_stdin_payload(
        self, python_code: str, inputs: dict
    ) -> str:
        """Merge user code and inputs into JSON for stdin.

        Args:
            python_code: User code with an execute() function.
            inputs: Dict of input handle values for the node.

        Returns:
            JSON string with __code__ key and all input keys.
        """
        payload = dict(inputs)
        payload["__code__"] = python_code
        return json.dumps(payload)

    def _parse_stdout(self, raw: str) -> dict | None:
        """Parse subprocess stdout as JSON.

        Args:
            raw: Raw stdout string from the subprocess.

        Returns:
            Parsed dict if valid JSON, None otherwise.
        """
        stripped = raw.strip()
        if not stripped:
            return None
        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            return None

    def _elapsed_ms(self, start: float) -> float:
        """Calculate elapsed time in milliseconds.

        Args:
            start: Start time from time.perf_counter().

        Returns:
            Elapsed milliseconds rounded to 2 decimals.
        """
        return round((time.perf_counter() - start) * 1000, 2)

    def _make_timeout_result(
        self, node_id: str, start: float
    ) -> NodeExecutionResult:
        """Create an error result for a timed-out node.

        Args:
            node_id: ID of the node that timed out.
            start: Start time for duration calculation.

        Returns:
            NodeExecutionResult with ERROR status.
        """
        return NodeExecutionResult(
            node_id=node_id,
            status=ExecutionStatus.ERROR,
            stderr=f"Execution timed out after {self.timeout}s",
            duration_ms=self._elapsed_ms(start),
        )

    def _make_error_result(
        self, node_id: str, stderr_text: str | None,
        returncode: int, duration: float
    ) -> NodeExecutionResult:
        """Create an error result for a failed subprocess.

        Args:
            node_id: ID of the failed node.
            stderr_text: Captured stderr output.
            returncode: Process exit code.
            duration: Execution duration in milliseconds.

        Returns:
            NodeExecutionResult with ERROR status.
        """
        return NodeExecutionResult(
            node_id=node_id,
            status=ExecutionStatus.ERROR,
            stderr=stderr_text or f"Process exited with code {returncode}",
            duration_ms=duration,
        )

    def execute(
        self, python_code: str, inputs: dict, node_id: str
    ) -> NodeExecutionResult:
        """Run user Python code in a sandboxed subprocess.

        Args:
            python_code: User code with an execute() function.
            inputs: Dict of handle-name to value from upstream.
            node_id: ID of the node being executed.

        Returns:
            NodeExecutionResult with status, output, stderr,
            and duration.
        """
        stdin_data = self._build_stdin_payload(python_code, inputs)
        start = time.perf_counter()

        try:
            proc = subprocess.run(
                [sys.executable, "-c", RUNNER_SCRIPT],
                input=stdin_data,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
        except subprocess.TimeoutExpired:
            return self._make_timeout_result(node_id, start)

        duration = self._elapsed_ms(start)
        stderr_text = proc.stderr.strip() or None

        if proc.returncode != 0:
            return self._make_error_result(
                node_id, stderr_text, proc.returncode, duration
            )

        return NodeExecutionResult(
            node_id=node_id,
            status=ExecutionStatus.SUCCESS,
            output_data=self._parse_stdout(proc.stdout),
            stderr=stderr_text,
            duration_ms=duration,
        )
