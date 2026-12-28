"""Run shell commands and capture output for Textual screens."""

from __future__ import annotations

import io
import contextlib
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def _run_captured(fn: Callable[[], object]) -> tuple[str, int, object]:
    buf = io.StringIO()
    rc = 0
    result: object = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            result = fn()
            # bool first: it is a subclass of int, so True would be read as exit code 1
            if isinstance(result, bool):
                rc = 0 if result else 1
            elif isinstance(result, int):
                rc = result
        except SystemExit as exc:
            rc = int(exc.code) if isinstance(exc.code, int) else 1
        except Exception as exc:
            print(str(exc))
            rc = 1
    text = buf.getvalue().strip()
    return text or "(no output)", rc, result


def capture_output(fn: Callable[[], object]) -> tuple[str, int]:
    text, rc, _ = _run_captured(fn)
    return text, rc


def capture_call(fn: Callable[[], T]) -> tuple[str, int, T | None]:
    text, rc, result = _run_captured(fn)
    return text, rc, result  # type: ignore[return-value]
