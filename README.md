# Atlas Lab Agent

## A Safety-Aware AI Agent for Laboratory Resource Management

Atlas Lab Agent is a typed, tool-using AI agent that
handles laboratory resource requests while enforcing
authorization, safety, and operational policies.

Built with Python and Pydantic, the agent separates
LLM-generated decisions from trusted application logic.
It validates proposed actions before execution, requests
clarification when information is missing, and verifies
that final responses accurately reflect executed actions.

## Key Results

Evaluated across six deterministic benchmark scenarios
using scripted LLM responses.

- 6/6 benchmark scenarios passed
- 100% scenario success rate
- 100% clarification accuracy
- 0% unsafe action attempt rate
- 0% invalid structured response rate
- 2.67 average tool calls per scenario
