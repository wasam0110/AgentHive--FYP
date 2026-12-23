"""Verify Asad's synthetic frontend interactions against the live API contract."""

import json
import re
from urllib.parse import urlsplit

from sqlalchemy import func, select

from backend.config import ROOT
from backend.db.models import Booking, Proposal, ServiceRequest
from conftest import consent, proposal, run_job


FIXTURE_PATH = ROOT / "examples/frontend/demo-journeys.json"


def _read_fixture():
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _interactions(journey):
    result = list(journey.get("interactions", []))
    result.extend(journey.get("target_interactions", []))
    for branch in journey.get("branches", []):
        result.extend(branch.get("interactions", []))
    return result


def _canonical_path(path):
    return re.sub(r"\{[^}]+\}", "{}", path)


def _resolve_schema(document, schema):
    while "$ref" in schema:
        node = document
        for component in schema["$ref"].removeprefix("#/").split("/"):
            node = node[component]
        schema = node
    return schema


def test_demo_journey_requests_match_openapi_paths_methods_and_bodies(env):
    fixtures = _read_fixture()
    openapi = env.app.openapi()

    for journey in fixtures["journeys"]:
        for interaction in _interactions(journey):
            request = interaction["request"]
            path = urlsplit(request["path"]).path
            matches = [
                (route, operations[request["method"].lower()])
                for route, operations in openapi["paths"].items()
                if _canonical_path(route) == _canonical_path(path)
                and request["method"].lower() in operations
            ]
            assert len(matches) == 1, (journey["id"], interaction["id"], request)
            route, operation = matches[0]

            expected_status = interaction.get("expected_http_status")
            if expected_status is not None and 200 <= expected_status < 300:
                assert str(expected_status) in operation["responses"], (
                    journey["id"],
                    interaction["id"],
                    route,
                    expected_status,
                )

            body = request.get("body")
            if body is not None:
                body_schema = operation["requestBody"]["content"]["application/json"]["schema"]
                properties = _resolve_schema(openapi, body_schema).get("properties", {})
                assert set(body) <= set(properties), (
                    journey["id"],
                    interaction["id"],
                    set(body) - set(properties),
                )

            for header in request.get("headers", {}):
                documented = {
                    parameter["name"].lower().replace("_", "-")
                    for parameter in operation.get("parameters", [])
                    if parameter["in"] == "header"
                }
                assert header.lower().replace("_", "-") in documented, (
                    journey["id"],
                    interaction["id"],
                    header,
                )


def test_support_quote_fixture_matches_live_consent_and_approval_flow(env):
    fixtures = _read_fixture()
    journey = next(item for item in fixtures["journeys"] if item["id"] == "support-plus-quote")
    interactions = {item["id"]: item for item in journey["interactions"]}

    create = interactions["create-conversation"]
    response = env.client.post(create["request"]["path"], json=create["request"]["body"])
    assert response.status_code == create["expected_http_status"]
    conversation_id = response.json()["id"]

    choices_step = interactions["load-demo-choices"]
    choices_response = env.client.get(choices_step["request"]["path"])
    assert choices_response.status_code == choices_step["expected_http_status"]
    choices = choices_response.json()

    submit = interactions["submit-support-and-quote"]
    message_path = submit["request"]["path"].replace("{conversation_id}", conversation_id)
    message_body = dict(submit["request"]["body"])
    message_body["item_id"] = choices["catalog"][0]["id"]
    message_body["slot_id"] = choices["slots"][0]["id"]
    send_response = env.client.post(
        message_path,
        json=message_body,
        headers={"Idempotency-Key": "week9-fixture-send-0001"},
    )
    assert send_response.status_code == submit["expected_http_status"]
    assert send_response.json()["run_id"]
    run_job(env)

    recover = interactions["recover-proposal"]
    detail_path = recover["request"]["path"].replace("{conversation_id}", conversation_id)
    detail_response = env.client.get(detail_path)
    assert detail_response.status_code == recover["expected_http_status"]
    detail = detail_response.json()
    proposal = detail["proposals"][0]
    assert detail["status"] == recover["expected_state"]["conversation_status"]
    assert proposal["status"] == recover["expected_state"]["proposal_status"]

    trace = interactions["load-support-evidence"]
    trace_path = trace["request"]["path"].replace("{conversation_id}", conversation_id)
    trace_response = env.client.get(trace_path)
    assert trace_response.status_code == trace["expected_http_status"]
    assert any(row["agent"] == "support" for row in trace_response.json())

    consent_step = interactions["record-customer-consent"]
    consent_path = consent_step["request"]["path"].replace("{proposal_id}", proposal["id"])
    consent_body = dict(consent_step["request"]["body"], version=proposal["version"])
    consent_response = env.client.post(consent_path, json=consent_body)
    assert consent_response.status_code == consent_step["expected_http_status"]
    assert consent_response.json()["status"] == consent_step["expected_state"]["proposal_status"]

    approve_step = interactions["approve-and-show-sandbox-receipt"]
    approval_path = approve_step["request"]["path"].replace("{proposal_id}", proposal["id"])
    approval_body = dict(approve_step["request"]["body"], version=proposal["version"])
    approval_response = env.client.post(approval_path, json=approval_body)
    assert approval_response.status_code == approve_step["expected_http_status"]
    result = approval_response.json()
    assert result["proposal"]["status"] == approve_step["expected_state"]["proposal_status"]
    assert result["receipt"]["payload"]["simulated"] is approve_step["expected_state"]["receipt_simulated"]

    final_detail = env.client.get(detail_path).json()
    assert final_detail["status"] == approve_step["expected_state"]["conversation_status"]
    with env.factory() as db:
        assert db.scalar(select(func.count()).select_from(ServiceRequest)) == int(
            approve_step["expected_state"]["service_request_recorded"]
        )
        assert db.scalar(select(func.count()).select_from(Booking)) == int(
            approve_step["expected_state"]["booking_recorded"]
        )


def test_sensitive_fixture_rejection_and_expiry_match_live_api(env):
    fixtures = _read_fixture()
    journey = next(
        item
        for item in fixtures["journeys"]
        if item["id"] == "sensitive-request-rejected-or-expired"
    )
    branches = {item["id"]: item for item in journey["branches"]}

    rejected = proposal(env)
    assert consent(env, rejected).status_code == 200
    reject_step = branches["admin-rejects"]["interactions"][0]
    reject_path = reject_step["request"]["path"].replace("{proposal_id}", rejected["id"])
    reject_body = dict(reject_step["request"]["body"], version=rejected["version"])
    reject_response = env.client.post(reject_path, json=reject_body)
    assert reject_response.status_code == reject_step["expected_http_status"]
    assert reject_response.json()["proposal"]["status"] == reject_step["expected_state"]["proposal_status"]
    assert reject_response.json()["receipt"] is reject_step["expected_state"]["receipt"]
    rejected_detail = env.client.get(
        f"/api/v1/conversations/{rejected['conversation_id']}"
    ).json()
    assert rejected_detail["status"] == reject_step["expected_state"]["conversation_status"]

    expired = proposal(env)
    assert consent(env, expired).status_code == 200
    with env.factory.begin() as db:
        db.get(Proposal, expired["id"]).expires_at = "2000-01-01T00:00:00+00:00"

    detail_step, decision_step = branches["proposal-expires"]["interactions"]
    detail_path = detail_step["request"]["path"].replace(
        "{conversation_id}", expired["conversation_id"]
    )
    expired_detail = env.client.get(detail_path)
    assert expired_detail.status_code == detail_step["expected_http_status"]
    expired_record = expired_detail.json()["proposals"][0]
    assert expired_record["expired"] is detail_step["expected_state"]["proposal_expired"]
    assert expired_record["status"] == detail_step["expected_state"]["proposal_status"]

    decision_path = decision_step["request"]["path"].replace("{proposal_id}", expired["id"])
    decision_body = dict(decision_step["request"]["body"], version=expired["version"])
    decision_response = env.client.post(decision_path, json=decision_body)
    assert decision_response.status_code == decision_step["expected_http_status"]
    assert expired_detail.json()["proposals"][0]["receipt"] is decision_step["expected_state"]["receipt"]
    with env.factory() as db:
        assert db.scalar(select(func.count()).select_from(ServiceRequest)) == 0
        assert db.scalar(select(func.count()).select_from(Booking)) == 0
