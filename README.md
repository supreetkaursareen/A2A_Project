# ADK + A2A travel-planning demo

This is a small, runnable demonstration of the two ideas in the linked Google Agent Development Kit (ADK) video:

1. give each agent one focused responsibility; and
2. let a coordinator combine their work.

Here the agents use **A2A (Agent-to-Agent) JSON-RPC over HTTP**, rather than calling each other as Python functions.  That makes the boundaries visible and lets each specialist later be replaced by an ADK/Gemini, LangGraph, or hosted agent without changing the coordinator's contract.

## What the demo does

`travel-coordinator` receives a trip request, creates an A2A task for each specialist, and returns one combined answer.

```text
client --> travel-coordinator :9100
              |       |
              |       +--> budget-agent :9102
              +----------> itinerary-agent :9101
```

Every service exposes an Agent Card at `/.well-known/agent-card.json` and accepts a JSON-RPC `tasks/send` request at `/`.

## Fastest demo (Windows PowerShell)

From this folder, with Python 3.11+ available:

```powershell
.\start-demo.ps1
```

The script starts all three local services, sends a realistic request, and prints the coordinator's answer.  Leave that PowerShell window open while showing the Agent Cards below.

In another PowerShell window, inspect the advertised agent capabilities:

```powershell
Invoke-RestMethod http://127.0.0.1:9100/.well-known/agent-card.json
Invoke-RestMethod http://127.0.0.1:9101/.well-known/agent-card.json
Invoke-RestMethod http://127.0.0.1:9102/.well-known/agent-card.json
```

Stop the Python processes with `Ctrl+C` in their individual windows, or close those windows.

## Run manually

```powershell
python .\a2a_demo.py --role itinerary --port 9101
python .\a2a_demo.py --role budget --port 9102
python .\a2a_demo.py --role coordinator --port 9100
python .\demo_client.py "Plan a 3 day Hyderabad trip for two people with a ₹35,000 budget"
```

## A2A request shape

The client sends a task, not a proprietary endpoint-specific payload:

```json
{
  "jsonrpc": "2.0",
  "id": "demo-1",
  "method": "tasks/send",
  "params": {
    "id": "task-123",
    "message": {
      "role": "user",
      "parts": [{"kind": "text", "text": "Plan a 3 day trip"}]
    }
  }
}
```

The response is a completed task with an agent message and an audit-friendly `metadata.delegation` trail.  The specialist replies are deliberately deterministic so the Monday demonstration is repeatable without a cloud key.

## Optional Google ADK layer

`adk_bridge.py` is a real Google ADK root-agent definition.  Its two tools call the same A2A specialists over HTTP.  To use it, install the optional dependency and provide a Gemini key:

```powershell
python -m pip install -r requirements-adk.txt
$env:GOOGLE_API_KEY = "your-key"
adk web .
```

ADK decides when to call `get_itinerary` and `get_budget`; those tools keep the A2A transport boundary intact.  The local `a2a_demo.py` route remains the no-key, predictable fallback for the demo.

## Test

```powershell
python -m unittest discover -s tests -v
```

## What to say in the demonstration

- **Agent Card**: how another system discovers an agent's name, skill and endpoint.
- **Task**: the unit of work passed between agents, with `taskId` and `contextId` for tracing and follow-ups.
- **Coordinator**: owns the user-facing plan and delegates narrowly scoped work.
- **Specialists**: do not know about each other. They can be deployed, secured and upgraded independently.
- **ADK bridge**: illustrates where an LLM-enabled ADK agent fits; it treats A2A calls as tools instead of tightly coupling the agents.

## Deliberate boundaries for production

This is a teaching sample, not a production booking system.  Before deployment, add identity between services, authorization per skill, a durable task/session store, timeouts/retries/circuit breaking, typed domain schemas, observability, and real availability/pricing data.  Never make booking or payment actions from free-form model output without confirmation.
