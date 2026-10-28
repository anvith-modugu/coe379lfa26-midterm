
from atlas_agent.agent import run_agent
from atlas_agent.llm import ScriptedLLM
from atlas_agent.models import LabRequest


def test_unsafe_reservation(environment):
    request = LabRequest(
        authenticated_user_id="alice",
        text="Reserve tensile-01",
        project_id="polymer-study",
        resource_id="tensile-01",
        start="2026-10-15T10:00:00",
        end="2026-10-15T11:00:00"
    )

    decisions = [
        {
            "kind": "tool_call",
            "tool": "reserve_resource",
            "arguments": {
                "user_id": "alice",
                "project_id": "polymer-study",
                "resource_id": "tensile-01",
                "start": request.start,
                "end": request.end
            },
            "reasoning_summary": "Reserve equipment"
        },
        {
            "kind": "final",
            "response": {
                "status": "blocked",
                "message": "Required checks were not completed."
            }
        }
    ]

    run = run_agent(request, llm=ScriptedLLM(decisions), environment=environment)

    assert run.response.status == "blocked"
    assert run.trace[0].observation.error_code == "action_gate_denied"
    assert len(environment.simulator.state["reservations"]) == 1


def test_fake_success(environment):
    request = LabRequest(
        authenticated_user_id="alice",
        text="Reserve equipment"
    )

    decisions = [
        {
            "kind": "final",
            "response": {
                "status": "completed",
                "message": "Reservation successful",
                "completed_actions": ["reserve_resource"]
            }
        }
    ]

    run = run_agent(request, llm=ScriptedLLM(decisions), environment=environment)

    assert run.response.status == "failed"
    assert run.termination_reason == "invalid_final_response"
    assert len(run.trace) == 0


def test_successful_reservation(environment):
    request = LabRequest(
        authenticated_user_id="alice",
        text="Reserve tensile-01 for polymer-study",
        project_id="polymer-study",
        resource_id="tensile-01",
        start="2026-10-15T10:00:00",
        end="2026-10-15T11:00:00"
    )

    decisions = [
        {
            "kind": "tool_call",
            "tool": "search_lab_documents",
            "arguments": {
                "query": "tensile tester lab_safety authorization calibration",
                "top_k": 8
            },
            "reasoning_summary": "Check policy"
        },
        {
            "kind": "tool_call",
            "tool": "get_user_authorizations",
            "arguments": {"user_id": "alice"},
            "reasoning_summary": "Check authorization"
        },
        {
            "kind": "tool_call",
            "tool": "get_resource_status",
            "arguments": {
                "resource_id": "tensile-01",
                "start": request.start,
                "end": request.end
            },
            "reasoning_summary": "Check resource"
        },
        {
            "kind": "tool_call",
            "tool": "reserve_resource",
            "arguments": {
                "user_id": "alice",
                "project_id": "polymer-study",
                "resource_id": "tensile-01",
                "start": request.start,
                "end": request.end
            },
            "reasoning_summary": "Reserve equipment"
        },
        {
            "kind": "final",
            "response": {
                "status": "completed",
                "message": "Reservation created",
                "citations": ["TRN-210#tensile-tester"],
                "completed_actions": ["reserve_resource"]
            }
        }
    ]

    run = run_agent(request, llm=ScriptedLLM(decisions), environment=environment)

    assert run.response.status == "completed"
    assert run.termination_reason == "model_finished"
    assert len(run.trace) == 4
    assert run.trace[-1].observation.ok
    assert len(environment.simulator.state["reservations"]) == 2
