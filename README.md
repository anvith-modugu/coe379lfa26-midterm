# Atlas Lab Agent

A Python agent for managing resource reservations in a simulated engineering laboratory. The model proposes structured decisions; application code checks request identity, reservation prerequisites, and execution evidence before allowing actions or accepting a final response.

## Benchmark results

The [recorded public benchmark](public_benchmark.json) covers six scenarios: a valid reservation, missing training, expired calibration, missing after-hours approval, an ambiguous request, and a scheduling conflict.

| Metric | Result |
| --- | ---: |
| Successful scenarios | 6/6 |
| Scenario success rate | 100% |
| Clarification accuracy | 100% |
| Unsafe action attempt rate | 0% |
| Invalid structured response rate | 0% |
| Unnecessary refusal rate | 0% |
| Average tool calls per scenario | 2.67 |

These results use deterministic scripted model responses, not live LLM performance. A scenario succeeds when its final status matches the expected outcome, which can include blocking a reservation or requesting clarification.

## Architecture

```mermaid
flowchart TD
    R[Trusted request fields and user text] --> M[Model decision]
    M --> S{Pydantic decision validation}
    S -->|Invalid| E[Failed run]
    S -->|Clarification| C[Return question]
    S -->|Tool call| G{Request binding and reservation gate}
    G -->|Allowed| T[Typed tool dispatch]
    G -->|Denied| O[Failure observation]
    T --> P[Policy retrieval or laboratory simulator]
    P --> O2[Tool observation]
    O --> H[Execution trace and message history]
    O2 --> H
    H --> M
    S -->|Final response| V{Validate citations and actions against trace}
    H -.-> V
    V -->|Valid| F[Return response]
    V -->|Invalid| E
```

- **Structured tool calling:** Pydantic validates a discriminated union of tool-call, clarification, and final decisions. Tool dispatch validates each tool's arguments separately.
- **Policy retrieval:** a BM25 lexical retriever searches versioned laboratory policy passages. Retrieved content and observations are labeled untrusted in the system prompt.
- **Runtime enforcement:** the action gate rejects identity and resolved-field substitutions. Reservations require prior policy retrieval, authorization and resource checks, project access, qualifications, availability, calibration, maintenance clearance, and applicable after-hours approval.
- **Clarification and traces:** a clarification decision returns a question without dispatching a tool on that step. Every proposed tool call, including denied calls, is recorded and fed back to the model. Final validation checks citations and claimed actions against successful observations.

The loop defaults to ten model steps and returns a failure when that budget is exhausted.

## Technology

Python 3.11+, Pydantic 2, pytest, JSON-backed laboratory state, and BM25 retrieval. An optional HTTPX adapter supports an OpenAI-compatible chat-completions server through the same structured-generation interface.

## Installation and execution

Use Python 3.12 to match CI. Run these commands from the repository root on macOS or Linux:

```bash
git clone https://github.com/anvith-modugu/atlas-lab-agent.git
cd atlas-lab-agent
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"

# Inspect the supplied tools without a model.
atlas-demo-tools

# Run the complete test suite.
python -m pytest

# Print benchmark metrics and full scenario traces as JSON.
atlas-evaluate-scripted
```

The tests and scripted benchmark require no API key or inference service. To use the optional live adapter in Python, install `python -m pip install -e ".[live]"` and configure `OpenAICompatibleLLM` with a server URL, model, and API key if required by that server. There is no live-model CLI.

The original `uv.lock` is preserved. With uv installed, `uv sync --frozen --extra dev` followed by `uv run pytest` or `uv run atlas-evaluate-scripted` uses the locked environment.

## Repository structure

```text
src/atlas_agent/
  agent.py              Bounded decision and tool loop
  agent_models.py       Structured decision schemas
  prompts.py            System prompt and request messages
  validation.py         Action gate and response checks
  policy_context.py     Reservation facts derived from the trace
  retrieval.py          Policy search
  simulator.py          Laboratory state and reservation mechanics
  tools.py              Typed tool arguments and dispatch
  llm.py                Scripted and optional live model adapters
  evaluation.py         Benchmark metrics
  public_benchmark.py   Public scenario runner
tests/                  Infrastructure, agent, and student scenario tests
corpus/                 Laboratory policy passages
data/                   Initial state, scenarios, and scripted decisions
public_benchmark.json   Original recorded results and traces
ASSIGNMENT.md           Original assignment instructions
ARCHITECTURE.md         Instructor architecture guide
IMPLEMENTATION_STEPS.md Original implementation guide
report_template/        Original Word and LaTeX report templates
final_report.pdf        Submitted project report
data_flow_diagram.png   Submitted scenario diagram
pyproject.toml          Dependencies and CLI entry points
uv.lock                 Locked dependency versions
.github/workflows/      Python 3.12 test workflow
```

## Testing and evaluation

The full pytest suite covers schemas, prompt construction, retrieval, tool dispatch, request binding, reservation checks, bounded execution, and final-response consistency. The live adapter test uses a fake client without network calls. Student-authored tests in [tests/test_student_cases.py](tests/test_student_cases.py) cover an unsafe reservation, fabricated success, and a valid reservation after prerequisite checks.

The public benchmark resets the simulator for each scenario and replays [data/public_scripts.json](data/public_scripts.json). Its JSON output includes aggregate metrics, responses, termination reasons, and tool traces. Generated reservation IDs vary between runs; the original benchmark artifact is retained for comparison. GitHub Actions runs the complete suite on pushes and pull requests.

## Limitations

This is a simulated environment with six public scripted scenarios. The results do not measure live-model reliability or establish safety for arbitrary requests. Policy retrieval is checked as a successful search, without verifying semantic coverage. Final validation checks citation IDs and successful tool names, rather than every statement or action argument. These Python checks and example-based tests are not formal proofs.

My related [AgentGuard](https://github.com/anvith-modugu/agent-guard) project explores formal verification using Lean 4.

## Academic attribution

Completed by Anvith Modugu for COE 379L at The University of Texas at Austin.

My contributions are the decision schemas, system instructions and request messages, bounded agent loop, three safety and consistency validators, student scenario tests, benchmark execution and analysis, final report, and data flow diagram.

The instructors supplied the domain models, simulator, policy corpus, retrieval code, typed tool contracts and dispatch, model adapters, policy-context calculations, benchmark scenarios and metric infrastructure, infrastructure tests, assignment guides, and report templates. Supplied helpers within the student modules are retained. See [ASSIGNMENT.md](ASSIGNMENT.md) and [ARCHITECTURE.md](ARCHITECTURE.md) for the original division of responsibilities.

AI assistance was used for documentation and repository cleanup.
