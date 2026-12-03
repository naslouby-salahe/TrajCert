from __future__ import annotations

import nox

_SRC = "src"
_REQUIREMENTS_LOCK = "requirements.lock"
# Semgrep runs in its own isolated tool environment so its dependencies stay out of the lock.
_SEMGREP = "semgrep@1.188.0"


@nox.session(reuse_venv=True)
def quality(session: nox.Session) -> None:
    _install_quality_environment(session)
    session.run("ruff", "format", "--check", "src", "tools", "noxfile.py")
    session.run("ruff", "check", "src", "tools", "noxfile.py")
    session.run("basedpyright")
    session.run("uvx", "--no-build", _SEMGREP, "--config", "semgrep", "--error", _SRC)
    session.run("lint-imports", env={"PYTHONPATH": _SRC})
    session.run("python", "tools/source_audit.py", _SRC)
    session.run("complexipy", _SRC)
    session.run(
        "vulture",
        _SRC,
        "--min-confidence",
        "100",
        "--ignore-names",
        "compression,use_dictionary,write_statistics",
    )
    session.run("deptry", ".")
    session.run("pip-audit", "--timeout", "60")


@nox.session(reuse_venv=True)
def tests(session: nox.Session) -> None:
    _install_quality_environment(session)
    session.run("pytest", "--cov=trajcert", "--cov-branch")


@nox.session(reuse_venv=True)
def verify(session: nox.Session) -> None:
    _install_quality_environment(session)
    session.run("pytest", "tests/architecture")
    session.run("mutmut", "run", "--max-children", "1")


def _install_quality_environment(session: nox.Session) -> None:
    session.install("--only-binary", ":all:", "--require-hashes", "-r", _REQUIREMENTS_LOCK)
    session.run("uv", "lock", "--check")
