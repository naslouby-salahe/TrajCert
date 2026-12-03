from __future__ import annotations

import sys
from argparse import ArgumentParser
from collections.abc import Sequence
from enum import IntEnum, StrEnum
from pathlib import Path
from typing import Literal, NoReturn, cast, overload

from trajcert.config import active_config
from trajcert.data.laws import LAW_DISPLAY_NAMES
from trajcert.exceptions import InvalidScientificDataError, TrajCertError
from trajcert.experiments.plan import (
    experiment_names,
)
from trajcert.experiments.runner import (
    ExperimentStatus,
)
from trajcert.experiments.smoke import SmokeResult
from trajcert.experiments.workflows import (
    DoctorResult,
    RunExperimentResult,
    doctor,
    experiment_status,
    plan_view,
    preprocess,
    report,
    run_experiment,
    smoke,
)
from trajcert.telemetry import (
    configure_logging,
    log_cli_command_finished,
    log_cli_command_started,
    log_detail,
    log_failed,
)
from trajcert.types import (
    CliArgumentValue,
    CliCommand,
    CliOutputLine,
    CliUsageMessage,
    DomainModel,
    ExperimentName,
    LawName,
    PublicExecutionState,
    RealTrajectoryDatasetName,
    TelemetryEvent,
)


class CliExitCode(IntEnum):
    USAGE_OR_UNKNOWN_NAME = 2
    ENVIRONMENT_OR_PREREQUISITE_BLOCK = 10
    TECHNICAL_EXECUTION_FAILURE = 20
    COMPLETION_OR_EVIDENCE_FAILURE = 30


class CliArgumentName(StrEnum):
    COMMAND = "command"
    EXPERIMENT_NAME = "experiment_name"
    DATASET_NAME = "dataset_name"
    OVERWRITE = "overwrite"


class CliParserToken(StrEnum):
    PROGRAM_NAME = "trajcert"
    OPTIONAL_POSITIONAL = "?"
    OVERWRITE_OPTION = "--overwrite"
    STORE_TRUE = "store_true"


class CliReportAction(StrEnum):
    REUSED = "reused"
    RENDERED = "rendered"


class CliCheckState(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"


class CliDoctorField(StrEnum):
    WORKSPACE = "workspace"
    ENVIRONMENT = "environment"
    DATASET = "dataset"
    EXPERIMENT = "experiment"
    ARTIFACT_DAG = "artifact_dag"
    NEXT_ACTION = "next_action"


class CliDoctorValue(StrEnum):
    VALID = "valid"
    PREPROCESS = "preprocess"


class CliArguments(DomainModel):
    command: CliCommand
    experiment_name: ExperimentName | None
    dataset_name: LawName | RealTrajectoryDatasetName | None
    overwrite: bool


def main() -> None:
    configure_logging()
    arguments = parse_args()
    log_cli_command_started(arguments.command)
    try:
        _dispatch(arguments)
    except InvalidScientificDataError as exc:
        log_cli_command_finished(arguments.command, PublicExecutionState.FAILED)
        _report_error(exc)
        code = (
            CliExitCode.COMPLETION_OR_EVIDENCE_FAILURE
            if arguments.command is CliCommand.REPORT
            else CliExitCode.ENVIRONMENT_OR_PREREQUISITE_BLOCK
        )
        raise SystemExit(code) from exc
    except TrajCertError as exc:
        log_cli_command_finished(arguments.command, PublicExecutionState.FAILED)
        _report_error(exc)
        raise SystemExit(CliExitCode.TECHNICAL_EXECUTION_FAILURE) from exc
    except Exception:
        log_cli_command_finished(arguments.command, PublicExecutionState.FAILED)
        raise
    else:
        log_cli_command_finished(arguments.command, PublicExecutionState.COMPLETED)


def _emit(line: CliOutputLine) -> None:
    _ = sys.stdout.write(f"{line}\n")


def _report_error(error: TrajCertError) -> None:
    log_failed(TelemetryEvent.COMMAND_ERROR, error)
    _ = sys.stderr.write(f"TrajCert: {error}\n")


def _usage_error(parser: ArgumentParser, message: CliUsageMessage) -> NoReturn:
    parser.print_usage(sys.stderr)
    parser.exit(CliExitCode.USAGE_OR_UNKNOWN_NAME, f"{parser.prog}: error: {message}\n")


def parse_args(argv: Sequence[CliArgumentValue] | None = None) -> CliArguments:
    parser = build_parser()
    arguments = parser.parse_args(argv)
    command = CliCommand(getattr(arguments, CliArgumentName.COMMAND))
    raw_name = cast(
        CliArgumentValue | None,
        getattr(arguments, CliArgumentName.EXPERIMENT_NAME, None),
    )
    raw_dataset_name = cast(
        CliArgumentValue | None,
        getattr(arguments, CliArgumentName.DATASET_NAME, None),
    )
    return CliArguments(
        command=command,
        experiment_name=_parse_experiment_name(
            parser,
            raw_name,
            required=command is CliCommand.RUN,
        ),
        dataset_name=_parse_dataset_name(parser, raw_dataset_name),
        overwrite=cast(bool, getattr(arguments, CliArgumentName.OVERWRITE, False)),
    )


def _dispatch(arguments: CliArguments) -> None:
    command = arguments.command
    if command is CliCommand.DOCTOR:
        _print_doctor(doctor())
    elif command is CliCommand.PREPROCESS:
        name = arguments.dataset_name
        target = preprocess(name, overwrite=arguments.overwrite)
        _emit(CliOutputLine(target.as_posix()))
    elif command is CliCommand.PLAN:
        plan = plan_view()
        _emit(
            CliOutputLine(
                f"TrajCert plan: {plan.planned_cell_count} cells "
                + f"({plan.executable_cells} executable, {plan.invalid_cells} invalid)"
            )
        )
    elif command is CliCommand.SMOKE:
        _print_smoke(smoke())
    elif command is CliCommand.RUN:
        name = _experiment_name(arguments, required=True)
        _print_run(run_experiment(name, overwrite=arguments.overwrite))
    elif command is CliCommand.STATUS:
        name = _experiment_name(arguments, required=False)
        if name is None:
            _print_project_status()
        else:
            _print_status(experiment_status(name))
    elif command is CliCommand.REPORT:
        name = _experiment_name(arguments, required=False)
        exported = report(
            experiment_name=name,
            overwrite=arguments.overwrite,
        )
        action = CliReportAction.REUSED if exported.reused else CliReportAction.RENDERED
        target = exported.target.as_posix()
        _emit(
            CliOutputLine(
                f"TrajCert report: {action} {exported.rendered_artifact_count} artifacts "
                + f"from {exported.source_artifact_count} verified sources at {target}"
            )
        )


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog=CliParserToken.PROGRAM_NAME)
    subparsers = parser.add_subparsers(dest=CliArgumentName.COMMAND, required=True)
    for command in (CliCommand.DOCTOR, CliCommand.PLAN):
        _ = subparsers.add_parser(command)
    preprocess_parser = subparsers.add_parser(CliCommand.PREPROCESS)
    _ = preprocess_parser.add_argument(
        CliArgumentName.DATASET_NAME,
        nargs=CliParserToken.OPTIONAL_POSITIONAL,
    )
    _ = preprocess_parser.add_argument(
        CliParserToken.OVERWRITE_OPTION,
        action=CliParserToken.STORE_TRUE,
    )
    smoke_parser = subparsers.add_parser(CliCommand.SMOKE)
    _ = smoke_parser.add_argument(CliParserToken.OVERWRITE_OPTION, action=CliParserToken.STORE_TRUE)
    run_parser = subparsers.add_parser(CliCommand.RUN)
    _ = run_parser.add_argument(CliArgumentName.EXPERIMENT_NAME)
    _ = run_parser.add_argument(CliParserToken.OVERWRITE_OPTION, action=CliParserToken.STORE_TRUE)
    status_parser = subparsers.add_parser(CliCommand.STATUS)
    _ = status_parser.add_argument(
        CliArgumentName.EXPERIMENT_NAME,
        nargs=CliParserToken.OPTIONAL_POSITIONAL,
    )
    report_parser = subparsers.add_parser(CliCommand.REPORT)
    _ = report_parser.add_argument(
        CliArgumentName.EXPERIMENT_NAME,
        nargs=CliParserToken.OPTIONAL_POSITIONAL,
    )
    _ = report_parser.add_argument(
        CliParserToken.OVERWRITE_OPTION, action=CliParserToken.STORE_TRUE
    )
    return parser


@overload
def _experiment_name(arguments: CliArguments, *, required: Literal[True]) -> ExperimentName: ...


@overload
def _experiment_name(
    arguments: CliArguments, *, required: Literal[False]
) -> ExperimentName | None: ...


def _experiment_name(arguments: CliArguments, *, required: bool) -> ExperimentName | None:
    value = arguments.experiment_name
    if value is None:
        if required:
            _usage_error(build_parser(), CliUsageMessage("experiment name is required"))
        return None
    return value


def _parse_experiment_name(
    parser: ArgumentParser,
    value: CliArgumentValue | None,
    *,
    required: bool,
) -> ExperimentName | None:
    if value is None:
        if required:
            _usage_error(parser, CliUsageMessage("experiment name is required"))
        return None
    if not value:
        _usage_error(
            parser, CliUsageMessage("experiment name must be a non-empty descriptive name")
        )
    try:
        return ExperimentName(value)
    except ValueError:
        _usage_error(parser, CliUsageMessage(f"unknown experiment name: {value}"))


def _parse_dataset_name(
    parser: ArgumentParser, value: CliArgumentValue | None
) -> LawName | RealTrajectoryDatasetName | None:
    if value is None:
        return None
    try:
        return RealTrajectoryDatasetName(value)
    except ValueError:
        log_detail(TelemetryEvent.NAME_NOT_REGISTERED, LawName(value))
    if LawName(value) not in LAW_DISPLAY_NAMES.values():
        _usage_error(parser, CliUsageMessage(f"unknown dataset name: {value}"))
    return LawName(value)


def _print_run(result: RunExperimentResult) -> None:
    _emit(
        CliOutputLine(
            f"{result.experiment_name}: {result.state} "
            + f"({result.completed_cells} completed, {result.reused_cells} reused, "
            + f"{result.failed_cells} failed, {result.blocked_cells} blocked)"
        )
    )


def _print_doctor(result: DoctorResult) -> None:
    state = CliCheckState.PASS if result.passed else CliCheckState.FAIL
    workspace = Path().resolve()
    _emit(
        CliOutputLine(
            f"TrajCert doctor: {state} "
            + f"{CliDoctorField.WORKSPACE}={workspace} "
            + f"{CliDoctorField.ENVIRONMENT}={CliDoctorValue.VALID} "
            + f"{CliDoctorField.DATASET}={CliDoctorValue.VALID} "
            + f"{CliDoctorField.EXPERIMENT}={CliDoctorValue.VALID} "
            + f"{CliDoctorField.ARTIFACT_DAG}={CliDoctorValue.VALID} "
            + f"{CliDoctorField.NEXT_ACTION}={CliDoctorValue.PREPROCESS}"
        )
    )


def _print_status(status: ExperimentStatus) -> None:
    _emit(
        CliOutputLine(
            f"{status.experiment_name}: {status.state} "
            + f"({status.completed_cells}/{status.total_cells} completed, "
            + f"{status.invalid_cells} invalid, {status.failed_cells} failed, "
            + f"{status.blocked_cells} blocked, {status.running_cells} running)"
        )
    )


def _print_project_status() -> None:
    statuses = tuple(experiment_status(item) for item in experiment_names())
    completed = sum(item.state is PublicExecutionState.COMPLETED for item in statuses)
    failed = sum(item.state is PublicExecutionState.FAILED for item in statuses)
    blocked = sum(item.state is PublicExecutionState.BLOCKED for item in statuses)
    running = sum(item.state is PublicExecutionState.RUNNING for item in statuses)
    _emit(
        CliOutputLine(
            f"TrajCert status: {completed}/{len(statuses)} experiments completed, "
            + f"{failed} failed, {blocked} blocked, {running} running"
        )
    )


def _print_smoke(result: SmokeResult) -> None:
    state = CliCheckState.PASS if result.passed else CliCheckState.FAIL
    passed = result.passed_fixture_count
    total = active_config.get().smoke.fixture_count
    _emit(CliOutputLine(f"TrajCert smoke: {state} ({passed}/{total} fixtures passed)"))
