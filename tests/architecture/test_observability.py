"""Fail-closed observability rules: no print, no silent handlers, logged external boundaries."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SOURCE_ROOT = Path(__file__).parents[2] / "src" / "trajcert"

_LOG_CALLS = frozenset(
    {"log_milestone", "log_detail", "log_recovered", "log_failed", "log_cli_command_finished"}
)
_TERMINAL_CALLS = frozenset({"_usage_error"})
_EXTERNAL_BOUNDARY_CALLS = frozenset({"subprocess.run", "ProcessPoolExecutor"})

# Pure numeric probes: the exception is the "no solution here" answer of a mathematical
# query evaluated many times per search, not an operational failure. Exact sites only.
_NUMERIC_PROBES = frozenset(
    {
        ("inference/projection.py", "_summary_at_aggregates"),
        ("math/enclosure.py", "_dyadic_nearest"),
        ("math/solver.py", "_residual_bracket"),
    }
)


def _called_names(node: ast.AST) -> set[str]:
    return {ast.unparse(item.func) for item in ast.walk(node) if isinstance(item, ast.Call)}


def _functions(tree: ast.Module) -> list[ast.FunctionDef]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]


def _print_calls(tree: ast.Module) -> list[ast.Call]:
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and ast.unparse(node.func) in {"print", "builtins.print"}
    ]


def _silent_handlers(tree: ast.Module) -> list[tuple[str, int]]:
    silent: list[tuple[str, int]] = []
    for function in _functions(tree):
        for handler in (n for n in ast.walk(function) if isinstance(n, ast.ExceptHandler)):
            raises = any(isinstance(item, ast.Raise) for item in ast.walk(handler))
            if not raises and not _called_names(handler) & (_LOG_CALLS | _TERMINAL_CALLS):
                silent.append((function.name, handler.lineno))
    return silent


def _unlogged_boundaries(tree: ast.Module) -> list[str]:
    return [
        function.name
        for function in _functions(tree)
        if _called_names(function) & _EXTERNAL_BOUNDARY_CALLS
        and not _called_names(function) & _LOG_CALLS
    ]


def _parsed_sources() -> list[tuple[str, ast.Module]]:
    return [
        (path.relative_to(SOURCE_ROOT).as_posix(), ast.parse(path.read_text(encoding="utf-8")))
        for path in sorted(SOURCE_ROOT.rglob("*.py"))
    ]


def test_production_never_prints() -> None:
    offenders = [
        f"{name}:{call.lineno}" for name, tree in _parsed_sources() for call in _print_calls(tree)
    ]
    assert not offenders, "\n".join(offenders)


def test_every_non_raising_handler_logs() -> None:
    offenders = [
        f"{name}:{line} {function}"
        for name, tree in _parsed_sources()
        for function, line in _silent_handlers(tree)
        if (name, function) not in _NUMERIC_PROBES
    ]
    assert not offenders, "\n".join(offenders)


def test_every_numeric_probe_exemption_is_still_needed() -> None:
    silent = {
        (name, function)
        for name, tree in _parsed_sources()
        for function, _ in _silent_handlers(tree)
    }
    assert silent >= _NUMERIC_PROBES, sorted(_NUMERIC_PROBES - silent)


def test_every_external_boundary_is_logged() -> None:
    offenders = [
        f"{name} {function}"
        for name, tree in _parsed_sources()
        for function in _unlogged_boundaries(tree)
    ]
    assert not offenders, "\n".join(offenders)


def test_cli_main_logs_command_start_and_every_outcome() -> None:
    tree = ast.parse((SOURCE_ROOT / "cli.py").read_text(encoding="utf-8"))
    main = next(function for function in _functions(tree) if function.name == "main")
    assert "log_cli_command_started" in _called_names(main)
    attempt = next(node for node in ast.walk(main) if isinstance(node, ast.Try))
    outcomes = [*(handler.body for handler in attempt.handlers), attempt.orelse]
    for body in outcomes:
        assert "log_cli_command_finished" in _called_names(ast.Module(body, []))


@pytest.mark.parametrize(
    "source",
    (
        "def f():\n    print('x')\n",
        "import builtins\ndef f():\n    builtins.print('x')\n",
    ),
)
def test_print_mutation_is_detected(source: str) -> None:
    assert _print_calls(ast.parse(source))


@pytest.mark.parametrize(
    "source",
    (
        "def f():\n    try:\n        g()\n    except ValueError:\n        pass\n",
        "def f():\n    try:\n        g()\n    except ValueError:\n        return None\n",
        "def f():\n    for x in y:\n        try:\n            g()\n"
        + "        except ValueError:\n            continue\n",
    ),
)
def test_swallowed_exception_mutation_is_detected(source: str) -> None:
    assert _silent_handlers(ast.parse(source))


@pytest.mark.parametrize(
    "source",
    (
        "def f():\n    subprocess.run(['git'])\n",
        "def f():\n    with ProcessPoolExecutor() as pool:\n        pass\n",
    ),
)
def test_unlogged_boundary_mutation_is_detected(source: str) -> None:
    assert _unlogged_boundaries(ast.parse(source))


def test_logged_handlers_reraises_and_pure_helpers_are_accepted() -> None:
    tree = ast.parse(
        "def f():\n    try:\n        g()\n    except ValueError as e:\n"
        + "        log_recovered(event, e)\n"
        + "def h():\n    try:\n        g()\n    except ValueError as e:\n"
        + "        raise RuntimeError from e\n"
        + "def square(x):\n    return x * x\n"
    )
    assert not _silent_handlers(tree)
    assert not _unlogged_boundaries(tree)
    assert not _print_calls(tree)
