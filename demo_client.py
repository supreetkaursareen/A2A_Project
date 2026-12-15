"""Send one A2A task to the local coordinator and show the complete response."""

from __future__ import annotations

import argparse
import json
import uuid

from a2a_demo import send_task


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="?", default="Plan a 3 day Hyderabad trip for two people with a ₹35,000 budget")
    args = parser.parse_args()
    response = send_task("http://127.0.0.1:9100/", args.prompt, f"demo-{uuid.uuid4().hex[:8]}")
    print(json.dumps(response, indent=2, ensure_ascii=False))
