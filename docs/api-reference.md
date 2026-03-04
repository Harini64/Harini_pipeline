# API Reference

## Overview

The Clara Answers Pipeline provides both programmatic APIs and internal APIs for extending functionality.

## Core Processing APIs

### Demo Processing API

#### Process Single Demo Call
```http
POST /api/v1/process-demo
Content-Type: application/json

{
  "transcript": "Full transcript text...",
  "account_id": "optional-account-id",
  "metadata": {
    "source": "manual",
    "timestamp": "2024-03-05T12:00:00Z"
  }
}
```

**Response:**
```json
{
  "success": true,
  "account_id": "generated-or-provided-id",
  "version": "v1",
  "outputs": {
    "account_memo": {...},
    "agent_spec": {...}
  },
  "processing_time_ms": 1250
}
```

#### Process Batch Demo Calls
```http
POST /api/v1/process-demo-batch
Content-Type: application/json

{
  "transcripts": [
    {"transcript": "...", "account_id": "acct1"},
    {"transcript": "...", "account_id": "acct2"}
  ],
  "options": {
    "parallel": true,
    "max_concurrent": 5
  }
}
```

### Onboarding Processing API

#### Process Onboarding Update
```http
POST /api/v1/process-onboarding
Content-Type: application/json

{
  "account_id": "existing-account-id",
  "transcript": "Onboarding transcript...",
  "metadata": {
    "source": "onboarding-call",
    "timestamp": "2024-03-05T12:00:00Z"
  }
}
```

**Response:**
```json
{
  "success": true,
  "account_id": "existing-account-id",
  "version": "v2",
  "changes": [
    "Updated business_hours: {...} -> {...}",
    "Added emergency_routing_rules: {...}"
  ],
  "outputs": {
    "account_memo_v2": {...},
    "agent_spec_v2": {...},
    "changelog": {...}
  }
}
```

## Configuration APIs

### Get Account Configuration
```http
GET /api/v1/accounts/{account_id}
```

**Response:**
```json
{
  "account_id": "example123",
  "versions": {
    "v1": {
      "account_memo": {...},
      "agent_spec": {...},
      "created_at": "2024-03-05T10:00:00Z"
    },
    "v2": {
      "account_memo": {...},
      "agent_spec": {...},
      "changelog": {...},
      "created_at": "2024-03-05T12:00:00Z"
    }
  }
}
```

### List All Accounts
```http
GET /api/v1/accounts?limit=50&offset=0&version=v2
```

**Response:**
```json
{
  "accounts": [
    {
      "account_id": "example123",
      "company_name": "Example Company",
      "version": "v2",
      "last_updated": "2024-03-05T12:00:00Z"
    }
  ],
  "total": 150,
  "limit": 50,
  "offset": 0
}
```

### Delete Account
```http
DELETE /api/v1/accounts/{account_id}
```

## Validation APIs

### Validate Account Memo
```http
POST /api/v1/validate/account-memo
Content-Type: application/json

{
  "account_memo": {...}
}
```

**Response:**
```json
{
  "valid": false,
  "errors": [
    {
      "field": "business_hours.start",
      "message": "Invalid time format"
    }
  ],
  "warnings": [
    {
      "field": "services_supported",
      "message": "No services specified"
    }
  ]
}
```

### Validate Agent Spec
```http
POST /api/v1/validate/agent-spec
Content-Type: application/json

{
  "agent_spec": {...}
}
```

## Export APIs

### Export Account Configuration
```http
GET /api/v1/accounts/{account_id}/export?format=json&version=v2
```

**Formats:** `json`, `yaml`, `csv`

### Export Batch Configurations
```http
POST /api/v1/export/batch
Content-Type: application/json

{
  "account_ids": ["acct1", "acct2", "acct3"],
  "format": "json",
  "include_changelogs": true
}
```

## Integration APIs

### Retell Integration
```http
POST /api/v1/integrations/retell/deploy
Content-Type: application/json

{
  "account_id": "example123",
  "version": "v2",
  "retell_config": {
    "api_key": "optional-api-key",
    "voice_id": "default"
  }
}
```

### Asana Integration
```http
POST /api/v1/integrations/asana/create-task
Content-Type: application/json

{
  "account_id": "example123",
  "task_type": "demo_processed|onboarding_completed",
  "custom_fields": {...}
}
```

## Monitoring APIs

### System Health
```http
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-03-05T12:00:00Z",
  "services": {
    "database": "healthy",
    "redis": "healthy",
    "n8n": "healthy"
  },
  "metrics": {
    "processing_queue_size": 0,
    "error_rate_1h": 0.02,
    "avg_processing_time_ms": 1250
  }
}
```

### Processing Statistics
```http
GET /api/v1/stats/processing?period=24h
```

**Response:**
```json
{
  "period": "24h",
  "demo_calls_processed": 45,
  "onboarding_updates": 12,
  "success_rate": 0.98,
  "avg_processing_time_ms": 1150,
  "error_breakdown": {
    "validation_errors": 1,
    "system_errors": 0
  }
}
```

## Webhook APIs

### Configure Webhook
```http
POST /api/v1/webhooks/configure
Content-Type: application/json

{
  "url": "https://your-app.com/webhook",
  "events": ["demo_processed", "onboarding_completed"],
  "secret": "webhook-secret",
  "active": true
}
```

### Webhook Events

#### Demo Processed
```json
{
  "event": "demo_processed",
  "timestamp": "2024-03-05T12:00:00Z",
  "data": {
    "account_id": "example123",
    "version": "v1",
    "company_name": "Example Company"
  }
}
```

#### Onboarding Completed
```json
{
  "event": "onboarding_completed",
  "timestamp": "2024-03-05T12:00:00Z",
  "data": {
    "account_id": "example123",
    "version": "v2",
    "changes_count": 5,
    "ready_for_production": true
  }
}
```

## Internal APIs

### Extraction Engine

#### Demo Data Extraction
```python
from extract_demo_data import DemoDataExtractor

extractor = DemoDataExtractor()
result = extractor.extract_from_transcript(transcript, account_id)
```

#### Onboarding Update Extraction
```python
from update_onboarding import OnboardingUpdater

updater = OnboardingUpdater()
success = updater.process_onboarding(account_id, transcript)
```

### Prompt Generation

#### Generate Agent Spec
```python
from generate_agent_prompt import AgentPromptGenerator

generator = AgentPromptGenerator()
agent_spec = generator.generate_agent_spec(account_memo)
```

### Validation

#### Schema Validation
```python
import jsonschema

def validate_account_memo(memo):
    with open('schemas/account_memo_schema.json') as f:
        schema = json.load(f)
    jsonschema.validate(memo, schema)
```

## Error Codes

| Code | Description | Resolution |
|------|-------------|------------|
| 400 | Bad Request | Invalid JSON or missing required fields |
| 401 | Unauthorized | Invalid API key or authentication |
| 404 | Not Found | Account ID or resource not found |
| 409 | Conflict | Account already exists or version conflict |
| 422 | Validation Error | Data validation failed |
| 429 | Rate Limited | Too many requests |
| 500 | Internal Error | Server error - check logs |

## Rate Limits

- **Standard Tier**: 100 requests/minute
- **Premium Tier**: 1000 requests/minute
- **Enterprise**: Unlimited

## SDK Examples

### Python SDK
```python
from clara_sdk import ClaraClient

client = ClaraClient(api_key="your-api-key")

# Process demo call
result = client.process_demo(
    transcript="Demo transcript...",
    account_id="example123"
)

# Get account configuration
account = client.get_account("example123", version="v2")
```

### JavaScript SDK
```javascript
import { ClaraClient } from '@clara-answers/sdk';

const client = new ClaraClient({ apiKey: 'your-api-key' });

// Process onboarding
const result = await client.processOnboarding({
  accountId: 'example123',
  transcript: 'Onboarding transcript...'
});
```

## Authentication

### API Key Authentication
```http
Authorization: Bearer your-api-key
X-Clara-API-Version: v1
```

### Webhook Authentication
```http
X-Clara-Webhook-Signature: sha256=computed-signature
```

Verify webhook signature:
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
```
