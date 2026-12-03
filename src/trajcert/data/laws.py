from __future__ import annotations

from itertools import pairwise
from math import isfinite
from typing import Self

import numpy as np
from pydantic import model_validator

from trajcert.config import active_config
from trajcert.exceptions import (
    InvalidPartitionError,
    InvalidProbabilityError,
    InvalidScientificDataError,
)
from trajcert.types import (
    BandCount,
    BandIndex,
    Count,
    DomainModel,
    LawKey,
    LawName,
    Mass,
    PartitionLabel,
    PartitionName,
    Probability,
    SlopeValue,
    TerminalHorizon,
    ToleranceValue,
    Vector,
    mass_tuple,
)


class TrajectoryPartition(DomainModel):
    name: PartitionName
    finest_band_count: BandCount
    band_count: BandCount
    terminal_horizon: TerminalHorizon
    boundaries: tuple[TerminalHorizon, ...]
    coarsening_map_from_finest: tuple[BandIndex, ...]

    @model_validator(mode="after")
    def validate_partition(self) -> Self:
        finest = self.finest_band_count
        bands = self.band_count
        horizon = self.terminal_horizon
        _validate_partition_shape(
            finest, bands, horizon, self.boundaries, self.coarsening_map_from_finest
        )
        boundary_values = self.boundaries
        if any(not isfinite(value) for value in boundary_values):
            raise InvalidPartitionError("partition boundaries must be finite")
        if any((left >= right for left, right in pairwise(boundary_values))):
            raise InvalidPartitionError("partition boundaries must be strictly increasing")
        if boundary_values[-1] != horizon:
            raise InvalidPartitionError("final partition boundary must equal the terminal horizon")
        mapped = self.coarsening_map_from_finest
        if any(value < 1 or value > bands for value in mapped):
            raise InvalidPartitionError("coarsening map contains an invalid coarse-band index")
        if mapped != _coarsening_map_values(finest, bands):
            raise InvalidPartitionError(
                "coarsening map is inconsistent with deterministic equal-width coarsening"
            )
        return self


def _validate_partition_shape(
    finest: BandCount,
    bands: BandCount,
    horizon: TerminalHorizon,
    boundaries: tuple[TerminalHorizon, ...],
    coarsening_map: tuple[BandIndex, ...],
) -> None:
    if finest <= 0 or bands <= 0:
        raise InvalidPartitionError("partition band counts must be positive")
    if bands > finest or finest % bands != 0:
        raise InvalidPartitionError(
            "partition must be a deterministic coarsening of the finest partition"
        )
    if not isfinite(horizon) or horizon <= 0.0:
        raise InvalidPartitionError("terminal horizon must be finite and positive")
    if len(boundaries) != bands:
        raise InvalidPartitionError("partition boundary count does not match band count")
    if len(coarsening_map) != finest:
        raise InvalidPartitionError("coarsening map length does not match finest band count")


def build_partition(
    finest_band_count: BandCount, band_count: BandCount, terminal_horizon: TerminalHorizon
) -> TrajectoryPartition:
    finest = finest_band_count
    bands = band_count
    horizon = terminal_horizon
    if finest <= 0 or bands <= 0 or bands > finest or (finest % bands != 0):
        raise InvalidPartitionError("invalid finest/coarse partition relationship")
    if not isfinite(horizon) or horizon <= 0.0:
        raise InvalidPartitionError("terminal horizon must be finite and positive")

    boundaries = tuple(horizon * band_index / bands for band_index in range(1, bands + 1))
    mapping = _coarsening_map_values(finest, bands)
    return TrajectoryPartition(
        name=partition_name(bands),
        finest_band_count=finest,
        band_count=bands,
        terminal_horizon=horizon,
        boundaries=boundaries,
        coarsening_map_from_finest=mapping,
    )


def partition_name(band_count: BandCount) -> PartitionName:
    bands = band_count
    if bands <= 0:
        raise InvalidPartitionError("partition band count must be positive")
    # A one-band partition is intrinsically the endpoint-only partition. Runtime
    # endpoint selection reads the validated configuration at its orchestration edge.
    if bands == 1:
        return PartitionName(PartitionLabel.ENDPOINT_ONLY)
    return PartitionName(f"{bands}-band partition")


def _is_refinement(fine: TrajectoryPartition, coarse: TrajectoryPartition) -> bool:
    return (
        fine.finest_band_count == coarse.finest_band_count
        and fine.terminal_horizon == coarse.terminal_horizon
        and (fine.band_count >= coarse.band_count)
        and (fine.band_count % coarse.band_count == 0)
    )


def coarsen_mass_vector(
    values: Vector, fine: TrajectoryPartition, coarse: TrajectoryPartition
) -> Vector:
    if len(values) != fine.band_count:
        raise InvalidPartitionError("mass vector length does not match fine partition")
    if not _is_refinement(fine, coarse):
        raise InvalidPartitionError("target partition is not a deterministic coarsening")
    if fine.band_count == coarse.band_count:
        return values
    ratio = fine.band_count // coarse.band_count
    return np.sum(values.reshape(-1, ratio), axis=1)


def _coarsening_map_values(finest: BandCount, bands: BandCount) -> tuple[BandIndex, ...]:
    return tuple((fine_band * bands - 1) // finest + 1 for fine_band in range(1, finest + 1))


class LawParameters(DomainModel):
    key: LawKey
    name: LawName
    theta: Probability
    q1: Probability
    q0: Probability
    lambda1: SlopeValue
    lambda0: SlopeValue


class FullLawProbabilities(DomainModel):
    harmful_resolved: Vector
    correct_resolved: Vector
    terminal_harmful: Mass
    terminal_correct: Mass

    @property
    def unresolved(self) -> Mass:
        return self.terminal_harmful + self.terminal_correct

    @property
    def total(self) -> Mass:
        return (
            np.sum(self.harmful_resolved)
            + np.sum(self.correct_resolved)
            + self.terminal_harmful
            + self.terminal_correct
        )


class PreparedSyntheticLaw(DomainModel):
    parameters: LawParameters
    harmful_resolved: tuple[Mass, ...]
    correct_resolved: tuple[Mass, ...]
    terminal_harmful: Mass
    terminal_correct: Mass
    partitions: tuple[TrajectoryPartition, ...]


def prepared_synthetic_law(
    parameters: LawParameters,
    full_law: FullLawProbabilities,
    partitions: tuple[TrajectoryPartition, ...],
) -> PreparedSyntheticLaw:
    return PreparedSyntheticLaw(
        parameters=parameters,
        harmful_resolved=mass_tuple(full_law.harmful_resolved),
        correct_resolved=mass_tuple(full_law.correct_resolved),
        terminal_harmful=full_law.terminal_harmful,
        terminal_correct=full_law.terminal_correct,
        partitions=partitions,
    )


def configured_laws() -> tuple[LawParameters, ...]:
    config = active_config.get()
    return tuple(
        (
            LawParameters(
                key=key,
                name=LAW_DISPLAY_NAMES[key],
                theta=law_config.theta,
                q1=law_config.q1,
                q0=law_config.q0,
                lambda1=law_config.lambda1,
                lambda0=law_config.lambda0,
            )
            for key, law_config in config.ordered_laws
        )
    )


def resolved_band_weights(band_count: BandCount, slope: SlopeValue) -> Vector:
    bands = band_count
    if bands <= 0:
        raise InvalidScientificDataError("band count must be positive")
    if not isfinite(slope):
        raise InvalidScientificDataError("law band slope must be finite")
    indices = np.arange(1, bands + 1, dtype=np.float64)
    center = (bands + 1) / 2.0
    logits = slope * (indices - center)
    shifted_logits = logits - logits.max()
    unnormalized_weights = np.asarray(np.exp(shifted_logits), dtype=np.float64)
    total_weight = float(unnormalized_weights.sum())
    if not isfinite(total_weight) or total_weight <= 0.0:
        raise InvalidScientificDataError("law band weights could not be normalized")
    return unnormalized_weights / total_weight


def build_full_law(parameters: LawParameters, band_count: BandCount) -> FullLawProbabilities:
    harmful_weights = resolved_band_weights(band_count, parameters.lambda1)
    correct_weights = resolved_band_weights(band_count, parameters.lambda0)
    theta = parameters.theta
    q1 = parameters.q1
    q0 = parameters.q0
    harmful_resolved_mass = theta * (1.0 - q1)
    correct_resolved_mass = (1.0 - theta) * (1.0 - q0)
    return FullLawProbabilities(
        harmful_resolved=harmful_resolved_mass * harmful_weights,
        correct_resolved=correct_resolved_mass * correct_weights,
        terminal_harmful=theta * q1,
        terminal_correct=(1.0 - theta) * q0,
    )


LAW_DISPLAY_NAMES: dict[LawKey, LawName] = {
    LawKey.NO_PATH_DEPENDENCE: LawName("No outcome-path dependence"),
    LawKey.TIMING_HARMFUL_LATE: LawName("Timing only: harmful outcomes resolve late"),
    LawKey.TERMINAL_HARMFUL_UNRESOLVED: LawName(
        "Terminal only: harmful outcomes remain unresolved"
    ),
    LawKey.TIMING_TERMINAL_HARMFUL_LATE: LawName(
        "Timing and terminal: harmful outcomes resolve late"
    ),
    LawKey.TIMING_TERMINAL_HARMFUL_EARLY: LawName(
        "Timing and terminal: harmful outcomes resolve early"
    ),
    LawKey.HIGH_UNRESOLVEDNESS: LawName("High terminal unresolvedness"),
    LawKey.LOW_PREVALENCE: LawName("Low error prevalence"),
    LawKey.HIGH_PREVALENCE: LawName("High error prevalence"),
    LawKey.INTRINSIC_IMPOSSIBILITY: LawName("Intrinsic safety impossibility"),
    LawKey.NEAR_DEGENERACY: LawName("Near numerical degeneracy"),
    LawKey.SAME_ENDPOINT_NO_TIMING: LawName("Same endpoint without timing information"),
    LawKey.SAME_ENDPOINT_WITH_TIMING: LawName("Same endpoint with timing information"),
    LawKey.STRONG_TIMING_LATE: LawName("Strong timing contrast: harmful outcomes resolve late"),
    LawKey.STRONG_TIMING_NULL: LawName("Matched marginals without timing contrast"),
}


class ObservableSummary(DomainModel):
    partition: TrajectoryPartition
    harmful_by_band: Vector
    correct_by_band: Vector
    unresolved_mass: Mass
    resolved_harmful_mass: Mass
    resolved_correct_mass: Mass
    finite_band_mass: Vector
    harmful_rate_by_band: tuple[Probability | None, ...]

    @property
    def resolved_mass(self) -> Mass:
        return self.resolved_harmful_mass + self.resolved_correct_mass


class ObservableCounts(DomainModel):
    harmful_by_band: tuple[Count, ...]
    correct_by_band: tuple[Count, ...]
    unresolved: Count

    @property
    def total(self) -> Count:
        return sum(self.harmful_by_band) + sum(self.correct_by_band) + self.unresolved


def summarize_observable_masses(
    partition: TrajectoryPartition,
    harmful_by_band: Vector,
    correct_by_band: Vector,
    unresolved_mass: Mass,
    comparison_guard: ToleranceValue,
) -> ObservableSummary:
    bands = partition.band_count
    if (
        harmful_by_band.ndim != 1
        or correct_by_band.ndim != 1
        or len(harmful_by_band) != bands
        or len(correct_by_band) != bands
    ):
        raise InvalidScientificDataError(
            "observable mass vectors must match the partition band count"
        )
    guard = comparison_guard
    if not isfinite(guard) or guard <= 0.0:
        raise InvalidScientificDataError("comparison guard must be finite and positive")
    if (
        not 0.0 <= unresolved_mass <= 1.0
        or not np.all(np.isfinite(harmful_by_band))
        or not np.all(np.isfinite(correct_by_band))
        or np.any((harmful_by_band < 0.0) | (harmful_by_band > 1.0))
        or np.any((correct_by_band < 0.0) | (correct_by_band > 1.0))
    ):
        raise InvalidProbabilityError("observable category masses must be finite and in [0, 1]")
    harmful_total = np.sum(harmful_by_band)
    correct_total = np.sum(correct_by_band)
    total = harmful_total + correct_total + unresolved_mass
    if abs(total - 1.0) > guard:
        raise InvalidProbabilityError(
            "observable masses do not sum to one within the configured comparison guard"
        )
    band_mass = harmful_by_band + correct_by_band
    harmful_rate = tuple(
        (
            None if (total_band := harmful + correct) <= 0.0 else harmful / total_band
            for harmful, correct in zip(harmful_by_band, correct_by_band, strict=True)
        )
    )
    return ObservableSummary(
        partition=partition,
        harmful_by_band=harmful_by_band,
        correct_by_band=correct_by_band,
        unresolved_mass=unresolved_mass,
        resolved_harmful_mass=harmful_total,
        resolved_correct_mass=correct_total,
        finite_band_mass=band_mass,
        harmful_rate_by_band=harmful_rate,
    )


def summarize_full_law(
    partition: TrajectoryPartition, full_law: FullLawProbabilities, comparison_guard: ToleranceValue
) -> ObservableSummary:
    if len(full_law.harmful_resolved) != partition.band_count:
        raise InvalidScientificDataError("full law resolution does not match the partition")
    return summarize_observable_masses(
        partition=partition,
        harmful_by_band=full_law.harmful_resolved,
        correct_by_band=full_law.correct_resolved,
        unresolved_mass=full_law.unresolved,
        comparison_guard=comparison_guard,
    )


def summarize_law_on_partition(
    parameters: LawParameters,
    partition: TrajectoryPartition,
    comparison_guard: ToleranceValue,
) -> ObservableSummary:
    """Merge the bands of the finest-resolution law; never regenerate it at a coarser K."""
    finest = partition.finest_band_count
    fine = build_partition(finest, finest, partition.terminal_horizon)
    summary = summarize_full_law(fine, build_full_law(parameters, finest), comparison_guard)
    return coarsen_summary(summary, partition, comparison_guard)


def coarsen_summary(
    summary: ObservableSummary,
    coarse_partition: TrajectoryPartition,
    comparison_guard: ToleranceValue,
) -> ObservableSummary:
    harmful = coarsen_mass_vector(summary.harmful_by_band, summary.partition, coarse_partition)
    correct = coarsen_mass_vector(summary.correct_by_band, summary.partition, coarse_partition)
    return summarize_observable_masses(
        partition=coarse_partition,
        harmful_by_band=harmful,
        correct_by_band=correct,
        unresolved_mass=summary.unresolved_mass,
        comparison_guard=comparison_guard,
    )
