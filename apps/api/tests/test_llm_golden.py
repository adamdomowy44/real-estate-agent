"""Golden-set replay for structured LLM outputs (U-14)."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from real_estate_agent.llm.filter_assistant import FilterProposalStrictModel
from real_estate_agent.llm.listing_verifier import VerifiedListingResult

# Traceability: UC-03 (assistant parse-filters) and UC-04 (ingest verification).

FIXTURE = Path(__file__).parent / "fixtures" / "llm_golden.json"


def _load() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.mark.uc("UC-04")
def test_listing_verifier_golden_set() -> None:
    for case in _load()["listing_verifier"]:
        result = VerifiedListingResult.model_validate(case["output"])
        assert result.elevator_status in {"yes", "no", "unknown"}


@pytest.mark.uc("UC-03")
def test_filter_assistant_golden_set() -> None:
    for case in _load()["filter_assistant"]:
        proposal = FilterProposalStrictModel.model_validate(case["output"])
        assert proposal.max_price_pln == Decimal(750000)
