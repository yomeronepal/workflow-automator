from __future__ import annotations

import json
import subprocess
import sys
import time
import textwrap

from models.schemas import ExecutionStatus, NodeExecutionResult

DEFAULT_TIMEOUT_SECONDS = 5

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


def _build_stdin_payload(python_code: str, inputs: dict) -> str:
    """Merge user code and inputs into a single JSON payload for stdin.

    Args:
        python_code: The user-written Python code containing
            an execute() function.
        inputs: Dict of input handle values for the node.

    Returns:
        JSON string with __code__ key and all input keys.
    """
    payload = dict(inputs)
    payload["__code__"] = python_code
    return json.dumps(payload)


def _parse_stdout(raw: str) -> dict | None:
    """Parse the subprocess stdout as JSON.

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


def _elapsed_ms(start: float) -> float:
    """Calculate elapsed time in milliseconds.

    Args:
        start: Start time from time.perf_counter().

    Returns:
        Elapsed milliseconds rounded to 2 decimals.
    """
    return round((time.perf_counter() - start) * 1000, 2)


def execute_code_node(
    python_code: str,
    inputs: dict,
    node_id: str,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> NodeExecutionResult:
    """Run user Python code in an isolated subprocess.

    The user code must define an execute(inputs) function that
    returns a JSON-serializable dict. The function receives
    upstream node outputs as the inputs argument.

    Args:
        python_code: User code with an execute() function.
        inputs: Dict of handle-name to value from upstream.
        node_id: ID of the node being executed.
        timeout: Max seconds before the subprocess is killed.

    Returns:
        NodeExecutionResult with status, output, stderr, and
        duration.
    """
    stdin_data = _build_stdin_payload(python_code, inputs)
    start = time.perf_counter()

    try:
        proc = subprocess.run(
            [sys.executable, "-c", RUNNER_SCRIPT],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return NodeExecutionResult(
            node_id=node_id,
            status=ExecutionStatus.ERROR,
            stderr=f"Execution timed out after {timeout}s",
            duration_ms=_elapsed_ms(start),
        )

    duration = _elapsed_ms(start)
    stderr_text = proc.stderr.strip() or None

    if proc.returncode != 0:
        return NodeExecutionResult(
            node_id=node_id,
            status=ExecutionStatus.ERROR,
            stderr=stderr_text or f"Process exited with code {proc.returncode}",
            duration_ms=duration,
        )

    output_data = _parse_stdout(proc.stdout)
    return NodeExecutionResult(
        node_id=node_id,
        status=ExecutionStatus.SUCCESS,
        output_data=output_data,
        stderr=stderr_text,
        duration_ms=duration,
    )
