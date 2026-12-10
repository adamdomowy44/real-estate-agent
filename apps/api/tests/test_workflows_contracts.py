from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from real_estate_agent.llm.filter_assistant import FilterProposalStrictModel
from real_estate_agent.llm.gateway import FALLBACK_SLOT, PRIMARY_SLOT, build_model_list
from real_estate_agent.llm.listing_verifier import VerifiedListingResult
from real_estate_agent.workflows.delivery_workflow import DeliveryInput
from real_estate_agent.workflows.hatchet_client import GLOBAL_RPM_KEY, WORKER_POOL_NAME
from real_estate_agent.workflows.health_workflow import PortalHealthInput
from real_estate_agent.workflows.ingest_workflow import CityScanInput


def test_city_scan_input_strict_validation() -> None:
    payload = CityScanInput(city_slug="  krakow  ", property_type=" mieszkania ")
    assert payload.city_slug == "krakow"
    assert payload.property_type == "mieszkania"
    assert payload.mode == "full_scan"
    assert payload.requested_by_workspace_id is None

    with pytest.raises(ValidationError):
        CityScanInput(city_slug="krakow", property_type="mieszkania", unknown_field="nope")

    with pytest.raises(ValidationError):
        CityScanInput(city_slug="krakow", property_type="mieszkania", mode="invalid_mode")


def test_delivery_input_strict_validation() -> None:
    ws_id = uuid4()
    user_id = uuid4()
    payload = DeliveryInput(
        workspace_id=ws_id,
        user_id=user_id,
        listing_key="otodom:12345",
        quiet_delay_seconds=3600,
    )
    assert payload.workspace_id == ws_id
    assert payload.quiet_delay_seconds == 3600

    with pytest.raises(ValidationError):
        DeliveryInput(
            workspace_id=ws_id,
            user_id=user_id,
            listing_key="otodom:12345",
            quiet_delay_seconds=-1,
        )


def test_verified_listing_result_strict_model() -> None:
    result = VerifiedListingResult(
        floor_info="3/5",
        elevator_status="yes",
        street_display="ul. Kalwaryjska",
        quality_flags=["verified"],
    )
    assert result.elevator_status == "yes"

    with pytest.raises(ValidationError):
        VerifiedListingResult(elevator_status="maybe")

    with pytest.raises(ValidationError):
        VerifiedListingResult(extra_tool_call="rm -rf /")


def test_filter_proposal_strict_model_read_only() -> None:
    proposal = FilterProposalStrictModel(
        max_price_pln=Decimal(750000),
        require_elevator=True,
        explanation_pl="Obnizono budzet maksymalny i dodano wymog windy.",
    )
    assert proposal.max_price_pln == Decimal(750000)
    assert proposal.require_elevator is True

    with pytest.raises(ValidationError):
        FilterProposalStrictModel(
            explanation_pl="Propozycja",
            mutate_db=True,
        )


def test_llm_router_model_list_uses_distinct_slots_and_env_var_refs(monkeypatch) -> None:
    from real_estate_agent.config import settings

    monkeypatch.setattr(settings, "llm_main_model", "openai/gpt-4o-mini")
    monkeypatch.setattr(settings, "llm_fb1_model", "anthropic/claude-3-5-haiku-latest")
    models = build_model_list()
    assert len(models) == 2
    assert models[0]["model_name"] == PRIMARY_SLOT
    assert models[1]["model_name"] == FALLBACK_SLOT
    assert models[0]["litellm_params"]["api_key"] == "os.environ/LLM_MAIN_API_KEY"
    assert models[1]["litellm_params"]["api_key"] == "os.environ/LLM_FB1_API_KEY"
    assert GLOBAL_RPM_KEY == "rea:external-global-rpm"
    assert WORKER_POOL_NAME == "rea-python-pool"
    assert PortalHealthInput().portal_slugs == []


def test_strict_inputs_carry_trace_id() -> None:
    tid = uuid4()
    assert (
        CityScanInput(city_slug="krakow", property_type="mieszkania", trace_id=tid).trace_id
        == tid
    )
    assert (
        DeliveryInput(
            workspace_id=uuid4(), user_id=uuid4(), listing_key="otodom:1", trace_id=tid
        ).trace_id
        == tid
    )
    assert PortalHealthInput(trace_id=tid).trace_id == tid
