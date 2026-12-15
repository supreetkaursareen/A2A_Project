
# A2A Multi-Agent Travel Planner

## Overview

A multi-agent travel planning application built using the Agent-to-Agent (A2A) protocol. The application demonstrates how multiple AI agents communicate, delegate tasks, and collaborate to generate travel itineraries and estimate travel budgets.

## Features

- Multi-agent communication using A2A protocol.
- Coordinator agent for task orchestration.
- Itinerary agent for generating travel plans.
- Budget agent for estimating travel expenses.
- JSON-RPC 2.0 communication.
- Agent discovery using Agent Cards.
- Browser-based user interface.
- Optional Google ADK and Gemini integration.

## Architecture

The project consists of three specialized agents:

1. **Coordinator Agent**
   - Receives user travel requests.
   - Understands and coordinates tasks.
   - Delegates requests to specialist agents.
   - Combines responses into a final travel plan.

2. **Itinerary Agent**
   - Generates day-by-day travel itineraries.
   - Suggests travel activities and destinations.
   - Organizes travel schedules.

3. **Budget Agent**
   - Estimates travel expenses.
   - Calculates approximate trip costs.
   - Provides budget information.

## Technology Stack

- Python
- Agent-to-Agent (A2A) Protocol
- JSON-RPC 2.0
- Google Agent Development Kit (ADK)
- Gemini API (optional)
- HTML
- CSS
- JavaScript
- FastAPI / Python web framework (as implemented)

## Project Structure

```text
A2A_Project/
│
├── a2a_demo.py
├── web_demo.py
├── demo_client.py
├── adk_bridge.py
├── requirements-adk.txt
├── start-demo.ps1
│
└── README.md
```

## Prerequisites

- Python 3.10 or above
- Git
- Visual Studio Code (recommended)
- Google API Key (only for optional Gemini integration)

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/supreetkaursareen/A2A_Project.git
```

### Step 2: Navigate to the Project Directory

```bash
cd A2A_Project
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

If the repository contains a standard requirements.txt:

```bash
pip install -r requirements.txt
```

For the optional ADK integration, if the corresponding file exists:

```bash
pip install -r requirements-adk.txt
```

### Step 6: Run the Application

```bash
python web_demo.py
```

### Step 7: Open the Application

Open your browser and visit the local URL displayed in the terminal.

If the application uses port 8080:

```text
http://127.0.0.1:8080
```

## Optional: Google ADK and Gemini Integration

Set your Google API key in Windows PowerShell:

```powershell
$env:GOOGLE_API_KEY="YOUR_API_KEY"
```

Run the application in ADK mode, if supported:

```bash
python web_demo.py --adk
```

Replace YOUR_API_KEY with your actual Google API key.

**Important:** Never upload API keys, passwords, or credentials to GitHub.

## Example User Request

```text
Plan a 3-day trip to Hyderabad for 2 people with a budget of ₹35,000.
```

## Application Workflow

1. User enters a travel request through the web interface.
2. Coordinator Agent receives the request.
3. Coordinator Agent analyzes the request.
4. Itinerary Agent generates a day-by-day travel plan.
5. Budget Agent calculates estimated expenses.
6. Specialist agents return their responses.
7. Coordinator Agent combines the responses.
8. Final travel plan is displayed to the user.

## Example Output

- Travel destination and itinerary.
- Day-by-day travel schedule.
- Estimated travel expenses.
- Budget breakdown.
- Combined response from the coordinator agent.

## Key Learning Outcomes

- Understanding Agent-to-Agent communication.
- Implementing multi-agent architecture.
- Agent orchestration and task delegation.
- Working with JSON-RPC 2.0.
- Building Python-based AI applications.
- Integrating Google ADK and Gemini APIs.

## Future Enhancements

- Add hotel and flight recommendations.
- Integrate real-time travel information.
- Add more specialized agents.
- Improve budget optimization.
- Add user authentication and trip history.

## GitHub Repository

https://github.com/supreetkaursareen/A2A_Project

## Author

**Supreet Kaur Sareen**
