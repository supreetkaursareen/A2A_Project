"""Minimal, dependency-free A2A services for a repeatable local demonstration.

The transport uses JSON-RPC 2.0 with tasks/send and Agent Cards.  It purposely
keeps business logic deterministic; substitute the role handlers with ADK agents
when you want model-driven reasoning.
"""

from __future__ import annotations

import argparse
import json
import re
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

HOST = "127.0.0.1"
ROLE_PORTS = {"coordinator": 9100, "itinerary": 9101, "budget": 9102}


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def text_from(message: dict[str, Any]) -> str:
    """Return textual A2A parts, tolerating common text/type field variants."""
    return " ".join(
        str(part.get("text", ""))
        for part in message.get("parts", [])
        if part.get("kind") in (None, "text") or part.get("type") == "text"
    ).strip()


def make_task(task_id: str, context_id: str, answer: str, metadata: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": task_id,
        "contextId": context_id,
        "status": {
            "state": "completed",
            "timestamp": now(),
            "message": {"role": "agent", "parts": [{"kind": "text", "text": answer}]},
        },
        "artifacts": [{"name": "answer", "parts": [{"kind": "text", "text": answer}]}],
        "metadata": metadata,
    }


def trip_details(prompt: str) -> tuple[str, int, int]:
    """Extract a few harmless demo values while retaining useful defaults."""
    days = int(re.search(r"(\d+)\s*(?:day|days)", prompt, re.I).group(1)) if re.search(r"(\d+)\s*(?:day|days)", prompt, re.I) else 3
    people = int(re.search(r"(?:for|with)\s*(\d+)\s*(?:people|persons|travellers|travelers)", prompt, re.I).group(1)) if re.search(r"(?:for|with)\s*(\d+)\s*(?:people|persons|travellers|travelers)", prompt, re.I) else 2
    destination_match = re.search(r"(?:to|in|visit)\s+([A-Za-z][A-Za-z\s-]{2,30}?)(?:\s+(?:for|with|on|under|budget)|[,.]|$)", prompt, re.I)
    if not destination_match:
        # Supports the concise phrasing used in the live demo: "a 3 day Hyderabad trip".
        destination_match = re.search(r"\b\d+\s*(?:day|days)\s+([A-Za-z][A-Za-z\s-]{2,30}?)\s+trip\b", prompt, re.I)
    destination = destination_match.group(1).strip().title() if destination_match else "the destination"
    return destination, max(days, 1), max(people, 1)


def itinerary_answer(prompt: str) -> str:
    destination, days, people = trip_details(prompt)
    outline = [
        "Day 1: arrival, local orientation walk, and a flexible evening activity.",
        "Day 2: reserve the main cultural or nature attraction early; keep one meal unplanned.",
        "Day 3: choose a neighbourhood experience and leave a buffer for departure.",
    ]
    selected = outline[: min(days, len(outline))]
    if days > len(outline):
        selected.append(f"Days 4–{days}: repeat the morning/afternoon/evening rhythm with one rest block per day.")
    return f"Itinerary specialist — {destination}, {days} day(s), {people} traveller(s):\n" + "\n".join(f"- {item}" for item in selected)


def budget_answer(prompt: str) -> str:
    destination, days, people = trip_details(prompt)
    budget_match = re.search(r"(?:₹|INR\\s?)([\d,]+)", prompt, re.I)
    stated_budget = int(budget_match.group(1).replace(",", "")) if budget_match else None
    stay = days * people * 1600
    food = days * people * 800
    local = days * people * 350
    activities = days * people * 600
    subtotal = stay + food + local + activities
    answer = (
        f"Budget specialist — indicative {destination} estimate for {people} traveller(s), {days} day(s):\n"
        f"- Stay: ₹{stay:,}\n- Food: ₹{food:,}\n- Local transport: ₹{local:,}\n"
        f"- Activities: ₹{activities:,}\n- Estimated subtotal: ₹{subtotal:,}\n"
        "- Keep 15% contingency; prices are illustrative, not live quotes."
    )
    if stated_budget is not None:
        gap = stated_budget - subtotal
        answer += f"\n- Stated budget: ₹{stated_budget:,}; {'headroom' if gap >= 0 else 'shortfall'}: ₹{abs(gap):,}."
    return answer


def send_task(url: str, prompt: str, context_id: str) -> dict[str, Any]:
    task_id = f"task-{uuid.uuid4().hex[:12]}"
    payload = {
        "jsonrpc": "2.0",
        "id": task_id,
        "method": "tasks/send",
        "params": {
            "id": task_id,
            "contextId": context_id,
            "message": {"role": "user", "parts": [{"kind": "text", "text": prompt}]},
        },
    }
    request = Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=8) as response:  # nosec B310 - local sample endpoints are explicit
        envelope = json.loads(response.read().decode())
    if "error" in envelope:
        raise RuntimeError(envelope["error"]["message"])
    return envelope["result"]


class A2AService:
    def __init__(self, role: str, port: int):
        self.role = role
        self.port = port

    @property
    def name(self) -> str:
        return f"travel-{self.role}"

    def agent_card(self) -> dict[str, Any]:
        descriptions = {
            "coordinator": "Combines itinerary and budget answers into a traveller-ready plan.",
            "itinerary": "Creates a simple day-by-day trip outline.",
            "budget": "Produces an indicative trip-budget breakdown.",
        }
        return {
            "name": self.name,
            "description": descriptions[self.role],
            "version": "0.1.0",
            "protocolVersion": "0.3",
            "url": f"http://{HOST}:{self.port}/",
            "capabilities": {"streaming": False, "pushNotifications": False},
            "defaultInputModes": ["text/plain"],
            "defaultOutputModes": ["text/plain"],
            "skills": [{"id": self.role, "name": self.role.title(), "description": descriptions[self.role], "tags": ["travel", self.role]}],
        }

    def process(self, params: dict[str, Any]) -> dict[str, Any]:
        task_id = str(params.get("id") or f"task-{uuid.uuid4().hex[:12]}")
        context_id = str(params.get("contextId") or f"ctx-{uuid.uuid4().hex[:12]}")
        prompt = text_from(params.get("message", {}))
        if not prompt:
            raise ValueError("tasks/send requires a text message part")
        if self.role == "itinerary":
            answer = itinerary_answer(prompt)
            metadata = {"handledBy": self.name, "deterministic": True}
        elif self.role == "budget":
            answer = budget_answer(prompt)
            metadata = {"handledBy": self.name, "deterministic": True}
        else:
            answer, delegation = self.coordinate(prompt, context_id)
            metadata = {"handledBy": self.name, "delegation": delegation}
        return make_task(task_id, context_id, answer, metadata)

    def coordinate(self, prompt: str, context_id: str) -> tuple[str, list[dict[str, str]]]:
        workers = [("itinerary", ROLE_PORTS["itinerary"]), ("budget", ROLE_PORTS["budget"])]
        replies: list[str] = []
        delegation: list[dict[str, str]] = []
        for role, port in workers:
            url = f"http://{HOST}:{port}/"
            try:
                task = send_task(url, prompt, context_id)
                reply = text_from(task["status"]["message"])
                replies.append(reply)
                delegation.append({"agent": f"travel-{role}", "taskId": task["id"], "state": task["status"]["state"]})
            except (URLError, TimeoutError, RuntimeError) as exc:
                replies.append(f"{role.title()} specialist unavailable: {exc}")
                delegation.append({"agent": f"travel-{role}", "state": "failed"})
        return "Travel coordinator — consolidated plan\n\n" + "\n\n".join(replies), delegation


def handler_for(service: A2AService):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, code: int, data: dict[str, Any]) -> None:
            body = json.dumps(data, indent=2).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802 - required stdlib handler name
            if self.path == "/.well-known/agent-card.json":
                self.send_json(200, service.agent_card())
            elif self.path == "/health":
                self.send_json(200, {"status": "ok", "agent": service.name})
            else:
                self.send_json(404, {"error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802 - required stdlib handler name
            try:
                size = int(self.headers.get("Content-Length", "0"))
                request = json.loads(self.rfile.read(size).decode())
                if request.get("jsonrpc") != "2.0" or request.get("method") != "tasks/send":
                    raise ValueError("This demo supports JSON-RPC 2.0 method tasks/send")
                result = service.process(request.get("params", {}))
                self.send_json(200, {"jsonrpc": "2.0", "id": request.get("id"), "result": result})
            except (ValueError, json.JSONDecodeError) as exc:
                self.send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32602, "message": str(exc)}})

        def log_message(self, fmt: str, *args: Any) -> None:
            print(f"[{service.name}] {self.address_string()} - {fmt % args}")

    return Handler


def run_server(role: str, port: int) -> None:
    service = A2AService(role, port)
    server = ThreadingHTTPServer((HOST, port), handler_for(service))
    print(f"{service.name} listening at http://{HOST}:{port}")
    print(f"Agent Card: http://{HOST}:{port}/.well-known/agent-card.json")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping service.")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one local A2A travel-demo agent.")
    parser.add_argument("--role", choices=ROLE_PORTS, required=True)
    parser.add_argument("--port", type=int, help="Override the default port for the selected role.")
    args = parser.parse_args()
    run_server(args.role, args.port or ROLE_PORTS[args.role])
