import pytest
from pydantic import ValidationError

from backend.agents.workflow import Workflow
from backend.schemas.api import TaskDefinition


def test_task_definition_rejects_invalid_worker_intent_and_extra_fields():
    payload = {
        "task_id": "task-1",
        "run_id": "run-1",
        "conversation_id": "conversation-1",
        "intent_type": "catalog_enquiry",
        "assigned_worker": "executor",
        "dependencies": [],
        "input_payload": {},
        "created_at": "2026-12-02T15:00:00+05:00",
    }

    with pytest.raises(ValidationError):
        TaskDefinition.model_validate(payload)

    payload["assigned_worker"] = "sales"
    payload["intent_type"] = "unsupported_intent"
    with pytest.raises(ValidationError):
        TaskDefinition.model_validate(payload)

    payload["intent_type"] = "catalog_enquiry"
    payload["assigned_worker"] = "sales"
    payload["write_authorized"] = True
    with pytest.raises(ValidationError):
        TaskDefinition.model_validate(payload)


def test_supervisor_plan_is_typed_and_keeps_independent_workers_parallel():
    workflow = Workflow.__new__(Workflow)
    state = {
        "message": {
            "content": "I need support, a quote and an appointment",
            "item_id": "item-1",
            "slot_id": "slot-1",
            "_run_id": "run-1",
            "_conversation_id": "conversation-1",
        }
    }

    plan = workflow.build_task_plan(
        state,
        {"support": True, "sales": True, "scheduling": True, "manual": False},
    )
    tasks = [TaskDefinition.model_validate(task) for task in plan]
    by_worker = {task.assigned_worker: task for task in tasks}

    assert by_worker["support"].dependencies == []
    assert by_worker["sales"].dependencies == []
    assert by_worker["scheduling"].dependencies == [by_worker["sales"].task_id]
