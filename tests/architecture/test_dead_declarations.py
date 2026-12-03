"""Fail-closed dead-declaration rules for module-level names and enum members.

Function and method reachability from the CLI lives in test_cli_reachability.py; this
module covers what a call graph cannot see: types, constants, tables, and enum members.
"""

from __future__ import annotations

import ast
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

SOURCE_ROOT = Path(__file__).parents[2] / "src" / "trajcert"

_ENUM_BASES = frozenset({"Enum", "StrEnum", "IntEnum"})
_WHOLE_ENUM_BUILTINS = frozenset({"tuple", "list", "set", "frozenset", "sorted", "len"})
_ENTRY_POINTS = frozenset({"main", "_"})

# Members that only ever arrive from external input (YAML or the raw dataset), so no
# production expression names them. Exact enum names; each must stay necessary.
_PARSED_FROM_INPUT = frozenset(
    {
        "ConfigurationSchemaVersion",
        "CoverageStressSensitivityReference",
        "HitlIotDeviceType",
        "TimingInformationExpectation",
    }
)

type Sources = Mapping[str, ast.Module]


def _production_sources() -> Sources:
    return {
        path.relative_to(SOURCE_ROOT).as_posix(): ast.parse(path.read_text(encoding="utf-8"))
        for path in sorted(SOURCE_ROOT.rglob("*.py"))
    }


def _declared_names(statement: ast.stmt) -> list[str]:
    if isinstance(statement, (ast.FunctionDef, ast.ClassDef)):
        return [statement.name]
    if isinstance(statement, ast.Assign):
        return [target.id for target in statement.targets if isinstance(target, ast.Name)]
    if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
        return [statement.target.id]
    if isinstance(statement, ast.TypeAlias):
        return [statement.name.id]
    return []


def _references(node: ast.AST) -> set[str]:
    found: set[str] = set()
    for item in ast.walk(node):
        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load):
            found.add(item.id)
        elif isinstance(item, ast.Attribute):
            found.add(item.attr)
    return found


def _dead_names(sources: Sources) -> list[str]:
    statements = [(name, item) for name, tree in sources.items() for item in tree.body]
    references = [_references(item) for _, item in statements]
    dead: list[str] = []
    for index, (module, statement) in enumerate(statements):
        for declared in _declared_names(statement):
            if declared in _ENTRY_POINTS or declared.startswith("__"):
                continue
            if not any(declared in used for other, used in enumerate(references) if other != index):
                dead.append(f"{module}:{statement.lineno} {declared}")
    return dead


def _enum_classes(sources: Sources) -> list[tuple[str, ast.ClassDef]]:
    return [
        (module, node)
        for module, tree in sources.items()
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        and {ast.unparse(base) for base in node.bases} & _ENUM_BASES
    ]


def _whole_enum_uses(sources: Sources) -> set[str]:
    """Names of enums consumed as a whole: constructed by value, iterated, or materialized."""
    used: set[str] = set()
    for tree in sources.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                called = ast.unparse(node.func)
                used.add(called)
                if called in _WHOLE_ENUM_BUILTINS:
                    used.update(a.id for a in node.args if isinstance(a, ast.Name))
            elif isinstance(node, (ast.For, ast.comprehension)) and isinstance(node.iter, ast.Name):
                used.add(node.iter.id)
    return used


def _member_references(sources: Sources) -> set[tuple[str, str]]:
    return {
        (node.value.id, node.attr)
        for tree in sources.values()
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
    }


def _dead_members(sources: Sources) -> list[tuple[str, str]]:
    whole = _whole_enum_uses(sources)
    referenced = _member_references(sources)
    return [
        (node.name, target.id)
        for _, node in _enum_classes(sources)
        if node.name not in whole
        for item in node.body
        if isinstance(item, ast.Assign)
        for target in item.targets
        if isinstance(target, ast.Name) and (node.name, target.id) not in referenced
    ]


def test_no_dead_module_level_declarations() -> None:
    dead = _dead_names(_production_sources())
    assert not dead, "\n".join(dead)


def test_no_dead_enum_members() -> None:
    dead = [
        f"{enum}.{member}"
        for enum, member in _dead_members(_production_sources())
        if enum not in _PARSED_FROM_INPUT
    ]
    assert not dead, "\n".join(dead)


def test_every_parsed_input_exemption_is_still_needed() -> None:
    unreferenced = {enum for enum, _ in _dead_members(_production_sources())}
    assert unreferenced >= _PARSED_FROM_INPUT, sorted(_PARSED_FROM_INPUT - unreferenced)


def _synthetic(source: str) -> Sources:
    return {"synthetic.py": ast.parse(source)}


def test_dead_declaration_mutations_are_detected() -> None:
    for source, expected in (
        ("def unused():\n    pass\n", "unused"),
        ("class Dead:\n    def method(self):\n        pass\n", "Dead"),
        ("UNUSED_CONSTANT = 3\n", "UNUSED_CONSTANT"),
        ("class Unused(StrEnum):\n    A = 'a'\n", "Unused"),
        ("type Alias = int\n", "Alias"),
        ("def recursive():\n    recursive()\n", "recursive"),
    ):
        assert [item.split()[-1] for item in _dead_names(_synthetic(source))] == [expected]


def test_dead_enum_member_mutation_is_detected_and_whole_use_is_accepted() -> None:
    declared = "class Mode(StrEnum):\n    A = 'a'\n    B = 'b'\n"
    assert _dead_members(_synthetic(declared + "x = Mode.A\n")) == [("Mode", "B")]
    assert not _dead_members(_synthetic(declared + "x = tuple(Mode)\n"))
    assert not _dead_members(_synthetic(declared + "x = Mode(raw)\n"))


class _Unit(NamedTuple):
    name: str
    location: str
    owner: str | None
    automatic: bool
    references: frozenset[str]


_FRAMEWORK_DECORATORS = ("validator", "serializer", "override")


def _used_names(nodes: Sequence[ast.AST]) -> frozenset[str]:
    return frozenset(
        found
        for node in nodes
        for item in ast.walk(node)
        for found in (
            [item.id]
            if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load)
            else [item.attr]
            if isinstance(item, ast.Attribute)
            else [item.value]
            if isinstance(item, ast.Constant)
            and isinstance(item.value, str)
            and item.value.isidentifier()
            else []
        )
    )


def _class_units(module: str, node: ast.ClassDef) -> list[_Unit]:
    methods = [item for item in node.body if isinstance(item, ast.FunctionDef)]
    body = [item for item in node.body if not isinstance(item, ast.FunctionDef)]
    header = [*body, *node.bases, *node.decorator_list, *node.keywords]
    units = [_Unit(node.name, f"{module}:{node.lineno}", None, False, _used_names(header))]
    for method in methods:
        decorators = " ".join(ast.unparse(item) for item in method.decorator_list)
        automatic = method.name.startswith("__") or any(
            marker in decorators for marker in _FRAMEWORK_DECORATORS
        )
        location = f"{module}:{method.lineno}"
        units.append(_Unit(method.name, location, node.name, automatic, _used_names([method])))
    return units


def _unreachable_from_main(sources: Sources) -> list[str]:
    """Closure from `main`: a unit is live only if a live unit or import-time code names it."""
    units: list[_Unit] = []
    live_names = {"main"}
    for module, tree in sources.items():
        for statement in tree.body:
            if isinstance(statement, ast.ClassDef):
                units.extend(_class_units(module, statement))
                continue
            declared = [name for name in _declared_names(statement) if name not in {"_", "__all__"}]
            if declared:
                location = f"{module}:{statement.lineno}"
                units.append(_Unit(declared[0], location, None, False, _used_names([statement])))
            elif not isinstance(statement, (ast.Import, ast.ImportFrom)):
                live_names |= _used_names([statement])
    pending = units
    live_classes: set[str] = set()
    while True:
        reached = [
            unit
            for unit in pending
            if (unit.owner is None and unit.name in live_names)
            or (unit.owner in live_classes and (unit.automatic or unit.name in live_names))
        ]
        if not reached:
            return [f"{unit.location} {unit.name}" for unit in pending]
        for unit in reached:
            live_names |= unit.references
            if unit.owner is None:
                live_classes.add(unit.name)
        pending = [unit for unit in pending if unit not in reached]


def test_every_declaration_and_method_is_reachable_from_main() -> None:
    dead = _unreachable_from_main(_production_sources())
    assert not dead, "\n".join(dead)


def test_dead_cluster_and_dead_method_mutations_are_detected() -> None:
    for source, expected in (
        ("def main():\n    pass\ndef a():\n    b()\ndef b():\n    a()\n", ["a", "b"]),
        ("class C:\n    def dead(self):\n        pass\ndef main():\n    C()\n", ["dead"]),
        ("class D:\n    def run(self):\n        pass\ndef main():\n    pass\n", ["D", "run"]),
    ):
        found = [item.split()[-1] for item in _unreachable_from_main(_synthetic(source))]
        assert sorted(found) == expected
    accepted = "class C:\n    def go(self):\n        pass\ndef main():\n    C().go()\n"
    assert not _unreachable_from_main(_synthetic(accepted))
