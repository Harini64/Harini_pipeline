# Setup Guide for Clara Answers Pipeline

## Prerequisites

- Docker and Docker Compose installed
- Python 3.8+ (for local testing)
- Git
- 4GB+ RAM available
- 10GB+ disk space

## Quick Setup (5 minutes)

### 1. Clone and Setup
```bash
git clone <repository-url>
cd Harini_clara_AI
python scripts/setup.py
```

### 2. Start Services
```bash
docker-compose up -d
```

### 3. Access n8n
- URL: http://localhost:5678
- Username: clara
- Password: clara2024

### 4. Import Workflows
1. In n8n, go to "Workflows" → "Import from file"
2. Import `workflows/clara-demo-pipeline.json`
3. Import `workflows/clara-onboarding-pipeline.json`

## Detailed Setup

### Environment Configuration

#### Docker Services
The pipeline uses three main services:

1. **n8n** (Workflow Automation)
   - Port: 5678
   - Web UI: http://localhost:5678
   - Data volume: `./data/n8n`

2. **Redis** (Queue Management)
   - Port: 6379
   - Data volume: `./data/redis`

3. **PostgreSQL** (Optional - Persistent Storage)
   - Port: 5432
   - Uncomment in `docker-compose.yml` if needed

#### Directory Structure
```
Harini_clara_AI/
├── data/
│   ├── demo_calls/      # Demo call transcripts
│   ├── onboarding/      # Onboarding transcripts
│   ├── n8n/            # n8n configuration
│   └── redis/          # Redis data
├── outputs/
│   └── accounts/       # Generated configurations
├── scripts/            # Python processing scripts
├── workflows/          # n8n workflow definitions
└── schemas/           # JSON schemas for validation
```

### Configuration Files

#### config.json
Main pipeline configuration:
```json
{
  "pipeline": {
    "version": "1.0.0",
    "environment": "development",
    "timezone": "America/New_York"
  },
  "paths": {
    "demo_calls": "data/demo_calls",
    "onboarding": "data/onboarding",
    "outputs": "outputs/accounts"
  }
}
```

#### Environment Variables
Create `.env` file (optional):
```bash
# Asana Integration (optional)
ASANA_API_TOKEN=your_asana_token
ASANA_PROJECT_ID=1200000000000000
ASANA_ASSIGNEE_ID=1200000000000000

# Retell Integration (optional - requires paid plan)
RETELL_API_KEY=your_retell_api_key
```

## Data Preparation

### Demo Call Files
Place demo call transcripts in `data/demo_calls/`:
```
data/demo_calls/
├── company001_demo.txt
├── company002_demo.json
└── company003_demo.txt
```

**File naming convention:** `{account_id}_demo.{txt|json}`

**Transcript format:**
```text
Hi, this is John from Fire Safety Solutions. We provide fire protection services 
including sprinkler systems and fire alarms. Our business hours are Monday through 
Friday, 8 AM to 5 PM Eastern time...
```

### Onboarding Files
Place onboarding transcripts in `data/onboarding/`:
```
data/onboarding/
├── company001_onboarding.txt
├── company002_onboarding.json
└── company003_onboarding.txt
```

**File naming convention:** `{account_id}_onboarding.{txt|json}`

## Running the Pipeline

### Method 1: n8n Web UI (Recommended)
1. Start n8n: `docker-compose up -d`
2. Access http://localhost:5678
3. Execute workflows manually or on schedule

### Method 2: Command Line
```bash
# Process demo calls
python scripts/process_demo_batch.py

# Process onboarding updates
python scripts/process_onboarding_batch.py
```

### Method 3: API (Advanced)
```bash
# Start API server
python scripts/api_server.py

# Process via API
curl -X POST http://localhost:8000/process-demo \
  -H "Content-Type: application/json" \
  -d '{"transcript": "...", "account_id": "test123"}'
```

## Output Structure

### Generated Files
For each account, the pipeline generates:

```
outputs/accounts/{account_id}/
├── v1/
│   ├── account_memo.json      # Extracted configuration
│   └── agent_spec.json        # Retell agent configuration
└── v2/
    ├── account_memo.json      # Updated configuration
    ├── agent_spec.json        # Updated agent
    ├── changelog.json          # Change tracking
    └── changes.md             # Human-readable changes
```

### Account Memo Example
```json
{
  "account_id": "metro001",
  "company_name": "Metro Fire Protection",
  "business_hours": {
    "days": ["Mon", "Tue", "Wed", "Thu", "Fri"],
    "start": "07:00",
    "end": "18:00",
    "timezone": "America/Chicago"
  },
  "services_supported": ["fire_protection", "sprinkler_systems"],
  "emergency_definition": ["sprinkler leak", "fire alarm"],
  "version": "v1"
}
```

### Agent Spec Example
```json
{
  "agent_name": "Metro Fire Protection - Clara v1",
  "voice_style": "professional",
  "system_prompt": "You are Clara, a professional AI voice assistant...",
  "variables": {
    "timezone": "America/Chicago",
    "business_hours": {...},
    "emergency_routing": {...}
  },
  "version": "v1"
}
```

## Retell Integration

### Manual Import (Free Tier)
1. Copy agent spec from `outputs/accounts/{account_id}/v1/agent_spec.json`
2. Login to Retell dashboard
3. Create new agent
4. Paste system prompt
5. Configure voice settings
6. Set up phone numbers

### API Integration (Paid Tier)
```python
import requests

# Create agent via API
response = requests.post(
    "https://api.retell.ai/v1/agents",
    headers={"Authorization": f"Bearer {RETELL_API_KEY}"},
    json=agent_spec
)
```

## Troubleshooting

### Common Issues

#### 1. Docker won't start
```bash
# Check Docker status
docker --version
docker-compose --version

# Reset Docker
docker system prune -a
docker-compose down -v
docker-compose up -d
```

#### 2. n8n not accessible
```bash
# Check container status
docker-compose ps

# Check logs
docker-compose logs n8n

# Restart n8n
docker-compose restart n8n
```

#### 3. Scripts not working
```bash
# Check Python version
python --version

# Install dependencies
pip install -r requirements.txt

# Test extraction
python scripts/extract_demo_data.py
```

#### 4. File permissions (Linux/Mac)
```bash
# Fix permissions
chmod +x scripts/*.py
chmod -R 755 data/
chmod -R 755 outputs/
```

### Debug Mode

Enable debug logging:
```bash
# Set environment variable
export N8N_LOG_LEVEL=debug

# Or in docker-compose.yml
environment:
  - N8N_LOG_LEVEL=debug
```

### Performance Tuning

#### Large Batch Processing
```json
// config.json
{
  "processing": {
    "batch_size": 50,
    "timeout_seconds": 600,
    "max_concurrent": 5
  }
}
```

#### Memory Optimization
```yaml
# docker-compose.yml
services:
  n8n:
    environment:
      - N8N_BINARY_DATA_TTL=24
      - EXECUTIONS_DATA_PRUNE=true
      - EXECUTIONS_DATA_MAX_AGE=168
```

## Monitoring

### n8n Monitoring
- Access: http://localhost:5678/executions
- View: Active executions, error logs, performance metrics

### Log Files
```bash
# n8n logs
docker-compose logs -f n8n

# Pipeline logs
tail -f logs/pipeline.log

# Error logs
tail -f logs/errors.log
```

### Health Checks
```bash
# Check all services
docker-compose ps

# Test API endpoints
curl http://localhost:5678/healthz
```

## Security Considerations

### API Keys
- Store in environment variables
- Never commit to version control
- Rotate regularly

### Data Privacy
- Transcripts contain PII
- Encrypt sensitive data at rest
- Use secure file transfer

### Network Security
- Use HTTPS in production
- Implement firewall rules
- Regular security updates

## Production Deployment

### Scaling Considerations
- Load balancer for n8n
- Redis cluster for queue management
- PostgreSQL for persistent storage
- Monitoring and alerting

### Backup Strategy
```bash
# Backup data
docker run --rm -v clara_data:/data -v $(pwd):/backup alpine tar czf /backup/data-backup.tar.gz -C /data .

# Backup configurations
tar czf config-backup.tar.gz workflows/ scripts/ schemas/
```

### Disaster Recovery
1. Regular automated backups
2. Off-site storage
3. Recovery procedures documented
4. Regular testing of recovery process
