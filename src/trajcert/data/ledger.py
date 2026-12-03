from __future__ import annotations

from bisect import bisect_left
from enum import StrEnum
from typing import Self

from pydantic import field_validator, model_validator

from trajcert.data.laws import TrajectoryPartition
from trajcert.exceptions import DataIntegrityError
from trajcert.types import (
    ActionChannel,
    AgeUnit,
    BandIndex,
    ClientId,
    DomainModel,
    EpochId,
    EventId,
    OutcomeLabel,
    TerminalHorizon,
)


class LedgerIdentity(DomainModel):
    client_id: ClientId
    action_channel_id: ActionChannel
    epoch_id: EpochId


class LedgerEvent(DomainModel):
    event_id: EventId
    client_id: ClientId
    action_channel_id: ActionChannel
    epoch_id: EpochId
    issue_age_unit: AgeUnit
    terminal_horizon: TerminalHorizon
    adjudication_completion_age: AgeUnit | None
    correctness_label: OutcomeLabel | None

    @model_validator(mode="after")
    def validate_adjudication(self) -> Self:
        completion = self.adjudication_completion_age
        label = self.correctness_label
        if completion is None:
            if label is not None:
                raise DataIntegrityError(
                    "terminal-unresolved event cannot carry a correctness label"
                )
            return self
        if label is None:
            raise DataIntegrityError("finite adjudication requires a correctness label")
        if completion < self.issue_age_unit:
            raise DataIntegrityError("adjudication cannot precede issue")
        if completion > self.maturity_age_unit:
            raise DataIntegrityError(
                "finite adjudication cannot occur after the stored terminal horizon"
            )
        return self

    @property
    def identity(self) -> LedgerIdentity:
        return LedgerIdentity(
            client_id=self.client_id,
            action_channel_id=self.action_channel_id,
            epoch_id=self.epoch_id,
        )

    @property
    def maturity_age_unit(self) -> AgeUnit:
        maturity = self.issue_age_unit + self.terminal_horizon
        if maturity < self.issue_age_unit:
            raise DataIntegrityError("maturity cannot precede issue")
        return maturity


class EventLedger(DomainModel):
    identity: LedgerIdentity
    events: tuple[LedgerEvent, ...]

    @field_validator("events")
    @classmethod
    def validate_events(cls, events: tuple[LedgerEvent, ...]) -> tuple[LedgerEvent, ...]:
        identifiers = tuple(event.event_id for event in events)
        if len(identifiers) != len(set(identifiers)):
            raise DataIntegrityError("ledger contains duplicate event_id values")
        return tuple(sorted(events, key=lambda event: event.event_id))

    @model_validator(mode="after")
    def validate_identity(self) -> Self:
        if any(event.identity != self.identity for event in self.events):
            raise DataIntegrityError(
                "every ledger event must belong to the ledger client/channel/epoch identity"
            )
        return self


class MaturedCategoryKind(StrEnum):
    RESOLVED = "RESOLVED"
    TERMINAL_UNRESOLVED = "TERMINAL_UNRESOLVED"


class MaturedCategory(DomainModel):
    kind: MaturedCategoryKind
    band_index: BandIndex | None
    correctness_label: OutcomeLabel | None

    @model_validator(mode="after")
    def validate_shape(self) -> Self:
        if self.kind is MaturedCategoryKind.TERMINAL_UNRESOLVED:
            if self.band_index is not None or self.correctness_label is not None:
                raise DataIntegrityError(
                    "terminal-unresolved category cannot contain band or correctness values"
                )
            return self
        if self.band_index is None or self.correctness_label is None:
            raise DataIntegrityError("resolved category requires band and correctness values")
        return self


class MaturedEvent(DomainModel):
    event_id: EventId
    identity: LedgerIdentity
    maturity_age_unit: AgeUnit
    category: MaturedCategory


def mature_event(event: LedgerEvent, partition: TrajectoryPartition) -> MaturedEvent:
    if event.terminal_horizon != partition.terminal_horizon:
        raise DataIntegrityError("event terminal horizon is inconsistent with the partition")
    completion = event.adjudication_completion_age
    if completion is None:
        category = MaturedCategory(
            kind=MaturedCategoryKind.TERMINAL_UNRESOLVED,
            band_index=None,
            correctness_label=None,
        )
    else:
        elapsed = completion - event.issue_age_unit
        position = bisect_left(partition.boundaries, elapsed)
        if position >= partition.band_count:
            raise DataIntegrityError("finite adjudication is inconsistent with the partition")
        category = MaturedCategory(
            kind=MaturedCategoryKind.RESOLVED,
            band_index=position + 1,
            correctness_label=event.correctness_label,
        )
    return MaturedEvent(
        event_id=event.event_id,
        identity=event.identity,
        maturity_age_unit=event.maturity_age_unit,
        category=category,
    )


def mature_ledger(ledger: EventLedger, partition: TrajectoryPartition) -> tuple[MaturedEvent, ...]:
    matured = (mature_event(event, partition) for event in ledger.events)
    return tuple(
        sorted(
            matured,
            key=lambda event: (event.maturity_age_unit, event.event_id),
        )
    )
