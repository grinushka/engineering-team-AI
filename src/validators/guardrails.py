import ast
import re
from typing import Any, Tuple
import logging

logger = logging.getLogger(__name__)


class PythonCodeGuardrail:
    """Compact validator for agent-produced Python code (no markdown/prose)."""

    # Combined forbidden markdown/prose patterns
    _forbidden_re = re.compile(
        r"```|^#{1,6}\s|(\*\*.*\*\*)|(__.*__)|(\*[^`\n]+\*)|(_[^`\n]+_)",
        re.MULTILINE | re.IGNORECASE,
    )

    _prose_re = re.compile(r"^[A-Z][a-z]+(?:\s+[a-z]+){1,}.*\.$")  # simple sentence detector
    _valid_starts = ("#", '"""', "'''", "from ", "import ", "class ", "def ", "@", "\n", "\r")

    @staticmethod
    def validate(task_output: Any) -> Tuple[bool, str]:
        """
        Validate that `task_output` is raw Python code suitable for saving as a .py file.

        Returns:
            (True, code) on success
            (False, short_error_message) on failure
        """
        try:
            code = task_output.raw if hasattr(task_output, "raw") else str(task_output)
            stripped = code.strip()

            # Forbidden markdown/prose
            if PythonCodeGuardrail._forbidden_re.search(code):
                logger.debug("Rejected: forbidden markdown/prose detected")
                return False, "REJECTED: contains markdown or formatting (code fences, headers, bold/italic)."

            # Must start like a Python file
            if not any(stripped.startswith(s) for s in PythonCodeGuardrail._valid_starts):
                logger.debug("Rejected: invalid file start")
                return False, "REJECTED: file must start with imports, comments, docstring, class/def, or decorator."

            # First few non-empty lines must look like code, not prose
            for i, line in enumerate(code.splitlines()[:10], start=1):
                s = line.strip()
                if not s:
                    continue
                if PythonCodeGuardrail._prose_re.match(s):
                    logger.debug("Rejected: prose detected on line %d", i)
                    return False, f"REJECTED: prose detected on line {i}: {s!r}"

            # Must parse as Python
            try:
                tree = ast.parse(code)
            except SyntaxError as e:
                logger.debug("Rejected: syntax error: %s", e)
                return False, f"REJECTED: Python syntax error: {e}"

            # Must contain at least one function or class definition
            has_def = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for n in ast.walk(tree))
            if not has_def:
                logger.debug("Rejected: no function/class found")
                return False, "REJECTED: must contain at least one function or class definition."

            # Not suspiciously short
            if len(stripped) < 50:
                logger.debug("Rejected: code too short")
                return False, "REJECTED: code too short — provide a complete implementation."

            logger.info("PythonCodeGuardrail: validation passed")
            return True, code

        except Exception as exc:
            logger.exception("Validation error")
            return False, f"Validation error: {exc}"
