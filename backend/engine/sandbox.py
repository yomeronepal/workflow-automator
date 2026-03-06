"""Sandboxed Python code execution for workflow nodes.

This module will contain the subprocess-based execution harness that
runs user-supplied Python code in an isolated child process with a
configurable timeout. Inputs are passed as JSON, and results are read
from stdout. Errors are captured from stderr without crashing the host.
"""
