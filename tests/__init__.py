"""Shared test markers."""

from __future__ import annotations

from pathlib import Path

import pytest

requires_external_dataset = pytest.mark.skipif(
    not Path("data/raw/HITL-IoT/HITL-IoT_dataset.csv").is_file(),
    reason="the external HITL-IoT dataset is not available",
)
