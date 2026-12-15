"""Verify overview aggregates from persisted SQLAlchemy records."""

from datetime import datetime, timedelta, timezone

from backend.db.models import Conversation, Proposal, Run, Trace
from conftest import new_conversation


def test_overview_aggregates_persisted_business_models(env):
    conversation_ids = [new_conversation(env) for _ in range(3)]
    base = datetime.now(timezone.utc)
    starts = [base - timedelta(seconds=120), base - timedelta(seconds=60), base, base]
    completions = [
        base - timedelta(seconds=90),
        base - timedelta(seconds=30),
        None,
        None,
    ]

    with env.factory.begin() as db:
        for conversation_id, status in zip(
            conversation_ids, ["completed", "waiting_admin", "queued"]
        ):
            conversation = db.get(Conversation, conversation_id)
            conversation.status = status
            conversation.created_at = base.isoformat()

        runs = []
        for index, (created_at, completed_at) in enumerate(zip(starts, completions)):
            run = Run(
                conversation_id=conversation_ids[index % len(conversation_ids)],
                request_key=f"overview-test-{index}",
                request_hash=f"hash-{index}",
                input={},
                status="completed" if completed_at else "queued",
                created_at=created_at.isoformat(),
                completed_at=completed_at.isoformat() if completed_at else None,
            )
            db.add(run)
            db.flush()
            runs.append(run)

        proposals = [
            ("awaiting_admin", base + timedelta(hours=1), base - timedelta(hours=3)),
            ("awaiting_admin", base + timedelta(hours=1), base - timedelta(hours=1)),
            ("awaiting_admin", base - timedelta(seconds=1), base - timedelta(hours=5)),
            ("awaiting_customer", base + timedelta(hours=1), base - timedelta(hours=2)),
        ]
        for index, (status, expires_at, created_at) in enumerate(proposals):
            db.add(
                Proposal(
                    conversation_id=conversation_ids[index % len(conversation_ids)],
                    run_id=runs[index].id,
                    profile_hash=env.profile.fingerprint,
                    status=status,
                    payload={},
                    evidence=[],
                    expires_at=expires_at.isoformat(),
                    created_at=created_at.isoformat(),
                )
            )

        for index in range(13):
            db.add(
                Trace(
                    conversation_id=conversation_ids[index % len(conversation_ids)],
                    run_id=runs[0].id,
                    agent="support",
                    status="completed",
                    summary=f"overview-trace-{index}",
                    details={},
                    created_at=base.isoformat(),
                )
            )

    response = env.client.get("/api/v1/overview")

    assert response.status_code == 200
    result = response.json()
    assert result["total"] == 3
    assert result["completed"] == 1
    assert result["completion_rate"] == 33
    assert result["status_counts"] == {
        "completed": 1,
        "waiting_admin": 1,
        "queued": 1,
    }
    assert result["pending"] == 2
    assert result["oldest_pending"] == (base - timedelta(hours=3)).isoformat()
    assert result["average_seconds"] == 30.0
    assert result["series"][-1] == {"date": base.date().isoformat(), "count": 3}
    assert len(result["recent"]) == 12
    assert result["recent"][0]["summary"] == "overview-trace-12"
    assert result["recent"][-1]["summary"] == "overview-trace-1"
