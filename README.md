# TrajCert

Reference implementation for trajectory-aware partial-identification and sensitivity certification.

Core experiments generate synthetic data from configured laws; no scientific dataset is bundled. An optional HITL-IoT retrospective replay reads an externally supplied CSV from `data/raw/HITL-IoT` (not tracked; place or symlink the dataset there, or change `real_trajectory.dataset_root` in `configs/trajcert.yaml`) — diagnostic-only, not for external-validation or deployment claims.

## Setup

```bash
uv sync
```

## Workflow

```bash
trajcert doctor
trajcert preprocess
trajcert smoke
trajcert plan

trajcert run "<experiment name>"   # repeat per experiment, in plan order
trajcert run "Statistical Synthesis"   # always last

trajcert doctor
trajcert report
```

Reissuing a failed or downstream `run` command resumes from the nearest valid checkpoint; it does not restart the project. Results are reused only while the scientific source, configuration, lock file and environment are unchanged.

Runs may start one worker process per logical CPU. To limit them, prefix a command with `PYTHON_CPU_COUNT=N` (Python 3.13 or later).

## Experiments

Run in this order (`Statistical Synthesis` last, after every other experiment it depends on):

```bash
trajcert run "Legacy Partition Incoherence Check"
trajcert run "Path Information Decomposition"
trajcert run "Information Profile Convexity"
trajcert run "Minimum Compatibility Identity"
trajcert run "Sharp-Set Constructive Identity"
trajcert run "Refinement Dominance Identity"
trajcert run "Strict Timing-Gain Identity"
trajcert run "Safety-Boundary Identity"
trajcert run "Endpoint Special-Case Identity"
trajcert run "Anytime Projection Proof Check"
trajcert run "Population Complexity Proof Check"
trajcert run "Production Solver vs Independent Oracle"
trajcert run "Callback-Model Reduction Falsification"
trajcert run "Generic Information-Optimization Reduction"
trajcert run "Partition Coherence"
trajcert run "Same Endpoint, Different Timing"
trajcert run "Strict Timing Gain"
trajcert run "Compatibility Floor Behavior"
trajcert run "Sharpness Against Generic Oracle"
trajcert run "Safety and Intrinsic Impossibility"
trajcert run "Anytime Implementation Hand Cases"
trajcert run "Anytime Coverage Stress"
trajcert run "Anytime Certification Power"
trajcert run "Population Sensitivity Utility"
trajcert run "Trajectory Decision Value"
trajcert run "Failure Boundary Atlas"
trajcert run "Real-Trajectory Validation"
trajcert run "Foreign-Information Negative Control"
trajcert run "Computational Scaling"
trajcert run "Statistical Synthesis"
```

Pass `--overwrite` to force recomputation of an experiment's cells.

Population partitions with fewer than 8 bands are merged from the finest 8-band law; dedicated resolution stress tests and computational scaling generate their own laws. At zero heterogeneity, the foreign-information control reproduces the local condition exactly.

## Quality gates

```bash
make quality   # ruff, basedpyright, semgrep, import-linter, source audit, complexipy, vulture, deptry, pip-audit
make tests     # pytest with coverage
make verify    # architecture tests + mutation testing
```
