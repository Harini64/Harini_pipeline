# Clara Answers Automation Pipeline

## Overview
This automation pipeline transforms demo call recordings and onboarding sessions into production-ready Retell AI voice agents. It handles the complete journey from exploratory demo calls to operational agent configurations with proper versioning and change tracking.

## Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Demo Call     │ -> │  Extraction      │ -> │  v1 Agent Spec  │
│   Recording     │    │  Engine          │    │  (Preliminary)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
┌─────────────────┐    ┌──────────────────┐            │
│ Onboarding Call │ -> │  Update Engine   │ -> ────────┤
│ or Form         │    │  (v1 -> v2)      │            │
└─────────────────┘    └──────────────────┘            ▼
                                                ┌─────────────────┐
                                                │  v2 Agent Spec  │
                                                │  (Production)   │
                                                └─────────────────┘
```

## Key Features
- **Zero-cost operation** using free-tier tools and local processing
- **Version-controlled configurations** with clear change tracking
- **Robust data extraction** without hallucination
- **Production-ready prompts** following Clara's conversation hygiene
- **Batch processing** capabilities for multiple accounts
- **Idempotent operations** safe to run multiple times

## Project Structure
```
Harini_clara_AI/
├── workflows/           # n8n workflow exports
├── scripts/            # Python extraction and generation scripts
├── schemas/            # JSON schemas for data validation
├── outputs/
│   └── accounts/
│       └── <account_id>/
│           ├── v1/     # Demo-derived configurations
│           └── v2/     # Onboarding-updated configurations
├── data/               # Sample data and test cases
├── templates/          # Prompt templates
├── docker-compose.yml  # n8n setup
└── README.md
```

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.8+
- Git

### Setup
1. Clone this repository
2. Copy your data files to `/data/input/`
3. Run the setup script:
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

4. Start n8n:
```bash
docker-compose up -d
```

5. Access n8n at `http://localhost:5678`

### Running the Pipeline
1. Import the n8n workflow from `/workflows/clara-pipeline.json`
2. Place demo call files in `/data/demo_calls/`
3. Place onboarding files in `/data/onboarding/`
4. Execute the "Demo Processing" workflow
5. Execute the "Onboarding Updates" workflow

## Data Schemas

### Account Memo Structure
```json
{
  "account_id": "string",
  "company_name": "string",
  "business_hours": {
    "days": ["Mon", "Tue", "Wed", "Thu", "Fri"],
    "start": "08:00",
    "end": "17:00",
    "timezone": "America/New_York"
  },
  "services_supported": ["fire_protection", "sprinkler_systems"],
  "emergency_definition": ["sprinkler_leak", "fire_alarm"],
  "emergency_routing_rules": {
    "primary_contact": "phone_number",
    "fallback": "dispatch_team"
  },
  "non_emergency_routing_rules": {
    "voicemail": true,
    "callback_window": "24_hours"
  },
  "integration_constraints": ["no_sprinkler_jobs_in_servicetrade"],
  "questions_or_unknowns": [],
  "notes": "string"
}
```

### Agent Spec Structure
```json
{
  "agent_name": "string",
  "voice_style": "professional",
  "system_prompt": "string",
  "variables": {
    "timezone": "string",
    "business_hours": "object",
    "emergency_routing": "object"
  },
  "call_transfer_protocol": "object",
  "fallback_protocol": "object",
  "version": "v1|v2"
}
```

## Pipeline Stages

### Stage 1: Demo Call Processing
- Input: Demo call recording or transcript
- Output: v1 Account Memo + v1 Agent Spec
- Behavior: Extracts basic information, flags unknowns as questions

### Stage 2: Onboarding Updates
- Input: Onboarding call/form
- Output: v2 Account Memo + v2 Agent Spec + Changelog
- Behavior: Refines configurations, resolves questions, adds constraints

## Prompt Requirements

### Business Hours Flow
1. Greeting
2. Ask purpose
3. Collect name and number
4. Transfer or route
5. Fallback if transfer fails
6. Ask if they need anything else
7. Close call

### After-Hours Flow
1. Greeting
2. Ask purpose
3. Confirm emergency
4. If emergency: collect name, number, address immediately
5. Attempt transfer
6. If transfer fails: apologize and assure follow-up
7. If non-emergency: collect details and confirm follow-up
8. Ask if they need anything else
9. Close

## Zero-Cost Implementation

### Tools Used
- **n8n**: Self-hosted via Docker (free)
- **Python**: Local processing (free)
- **JSON/SQLite**: Local storage (free)
- **Retell**: Manual import step (free tier)

### LLM Strategy
The pipeline uses rule-based extraction and templating to avoid LLM costs. If needed, local open-source models can be integrated.

## Known Limitations
- Retell agent creation requires manual UI import on free tier
- Transcription requires local setup if only audio is provided
- No real-time webhook integrations on free tier

## Production Improvements
With paid access, we would add:
- Real-time Retell API integration
- Advanced transcription services
- Webhook-based task management
- Automated testing and validation
- Real-time monitoring and alerting

## Support
For issues and questions, refer to the troubleshooting section in `/docs/troubleshooting.md`.
