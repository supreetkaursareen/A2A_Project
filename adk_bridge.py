"""Optional ADK root agent whose tools call the local A2A specialists.

Run itinerary and budget services before starting ADK.  The file is separate so
the protocol-only demo has no cloud credential or third-party dependency.
"""

from a2a_demo import send_task, text_from

try:
    from google.adk.agents import Agent
except ImportError as exc:  # Makes the installation requirement obvious in local use.
    raise RuntimeError("Install optional dependencies with: python -m pip install -r requirements-adk.txt") from exc


def _ask(port: int, trip_request: str) -> str:
    """Call one remote specialist using an A2A tasks/send request."""
    task = send_task(f"http://127.0.0.1:{port}/", trip_request, "adk-travel-session")
    return text_from(task["status"]["message"])


def get_itinerary(trip_request: str) -> str:
    """Get a day-by-day itinerary from the remote A2A itinerary specialist."""
    return _ask(9101, trip_request)


def get_budget(trip_request: str) -> str:
    """Get an indicative cost breakdown from the remote A2A budget specialist."""
    return _ask(9102, trip_request)


root_agent = Agent(
    name="adk_travel_coordinator",
    model="gemini-2.5-flash",
    instruction=(
        "You are a travel coordinator. For every trip request, call both get_itinerary and get_budget. "
        "Combine their answers clearly. Explain that estimates are illustrative and do not make bookings."
    ),
    tools=[get_itinerary, get_budget],
)
