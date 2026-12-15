"""Keep Asad's synthetic frontend journey fixtures aligned with W05 scope."""

import json
from pathlib import Path

from backend.config import Profile, ROOT


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_frontend_fixtures_cover_prd_journeys_and_label_live_gaps():
    fixtures = _read_json(ROOT / "examples/frontend/demo-journeys.json")

    journeys = {journey["id"]: journey for journey in fixtures["journeys"]}
    assert set(journeys) == {
        "support-plus-quote",
        "sensitive-request-rejected-or-expired",
        "mixed-language-clarification-and-recovery",
    }
    assert fixtures["classification"].startswith("synthetic mock")
    assert journeys["mixed-language-clarification-and-recovery"]["implementation_status"] == (
        "target-only-backend-gap"
    )
    assert "does not persist a clarification question" in journeys[
        "mixed-language-clarification-and-recovery"
    ]["blocker"]


def test_mutating_mock_interactions_use_current_safe_request_contract():
    fixtures = _read_json(ROOT / "examples/frontend/demo-journeys.json")

    interactions = []
    for journey in fixtures["journeys"]:
        interactions.extend(journey.get("interactions", []))
        interactions.extend(journey.get("target_interactions", []))
        for branch in journey.get("branches", []):
            interactions.extend(branch["interactions"])

    for interaction in interactions:
        request = interaction["request"]
        assert request["method"] in {"GET", "POST"}
        assert request["path"].startswith("/api/v1/")
        if request["method"] == "POST" and request["path"].endswith("/messages"):
            assert request["headers"]["Idempotency-Key"]
        if request["path"].endswith("/decision") or request["path"].endswith("/confirmation"):
            assert request["body"]["version"]


def test_profile_screen_mocks_follow_configured_labels_currency_and_capabilities():
    fixtures = _read_json(ROOT / "examples/frontend/profile-screen-mocks.json")
    assert fixtures["classification"].startswith("synthetic profile-driven")
    assert set(fixtures["source_endpoints"]) == {
        "/api/v1/profile",
        "/api/v1/reference-data",
    }

    screens = {}
    for item in fixtures["profiles"]:
        profile_path = ROOT / "examples/business-profiles" / Path(item["profile_file"]).name
        profile = Profile.model_validate_json(profile_path.read_text(encoding="utf-8"))
        screen = item["screen"]
        screens[profile.business_id] = screen

        assert screen["business_name"]["value"] == profile.display_name
        assert screen["labels"]["customer"]["value"] == profile.terminology["customer"]
        assert screen["labels"]["catalog_item"]["value"] == profile.terminology["catalog_item"]
        assert set(screen["enabled_capabilities"]) == set(profile.capabilities)
        assert screen["quote"]["currency"] == profile.currency
        assert screen["quote"]["amount_source"] == "reference_data.catalog[].price"
        assert screen["quote"]["currency_source"] == "profile.currency"
        assert screen["appointment"]["timezone"] == profile.timezone
        assert screen["appointment"]["timezone_source"] == "profile.timezone"
        assert screen["appointment"]["example_starts_at"] is None

        seed_path = ROOT / "examples/seed-fixtures" / f"{profile.business_id}.json"
        seed_fixture = _read_json(seed_path)
        example_item = next(
            item for item in seed_fixture["items"] if item["name"] == screen["quote"]["example_item"]
        )
        assert screen["quote"]["amount"] == example_item["price"]

    profile_a = Profile.model_validate_json(
        (ROOT / "examples/business-profiles/profile-a.json").read_text(encoding="utf-8")
    )
    profile_b = Profile.model_validate_json(
        (ROOT / "examples/business-profiles/profile-b.json").read_text(encoding="utf-8")
    )
    assert screens[profile_a.business_id]["appointment"]["control"] == (
        "show_only_when_enabled_and_slots_exist"
    )
    assert screens[profile_b.business_id]["appointment"]["control"] == "hidden_when_disabled"
    assert profile_a.currency != profile_b.currency
    assert profile_a.timezone != profile_b.timezone
    assert (
        screens[profile_a.business_id]["labels"]["catalog_item"]["value"]
        != screens[profile_b.business_id]["labels"]["catalog_item"]["value"]
    )
