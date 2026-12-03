from __future__ import annotations

from trajcert.experiments.plan import (
    EXPERIMENT_CATALOG,
    DependencyPolicy,
    SeedPolicy,
    coordinate_handler_for,
    dependency_policy_for,
    execution_handler_for,
    experiment_names,
    seed_policy_for,
)
from trajcert.types import ExperimentName


def test_catalog_is_the_complete_unique_experiment_authority() -> None:
    names = experiment_names()
    assert names == tuple(item.name for item in EXPERIMENT_CATALOG)
    assert set(names) == set(ExperimentName)
    assert len(names) == len(set(names))


def test_only_explicitly_nonapplicable_experiments_lack_runnable_handlers() -> None:
    declared_nonapplicable = {
        definition.name
        for definition in EXPERIMENT_CATALOG
        if definition.coordinate_handler is None or definition.execution_handler is None
    }
    assert declared_nonapplicable == set()
    for definition in EXPERIMENT_CATALOG:
        if definition.name in declared_nonapplicable:
            assert definition.dependency_policy is DependencyPolicy.NONAPPLICABLE
        else:
            assert definition.coordinate_handler is not None
            assert definition.execution_handler is not None
            assert definition.dependency_policy is not DependencyPolicy.NONAPPLICABLE


def test_catalog_owns_every_experiment_policy() -> None:
    for name in ExperimentName:
        assert coordinate_handler_for(name) is not None
        assert dependency_policy_for(name) in DependencyPolicy
        assert seed_policy_for(name) in SeedPolicy
        assert execution_handler_for(name) is not None
