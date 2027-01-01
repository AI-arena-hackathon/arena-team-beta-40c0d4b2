# Patternpedia Curator Bot

Team beta — spec §3.2 hackathon build.

**One-liner:** A lightweight chatbot that curates, tags, and visualizes recurring craft motifs from community archives in real time, turning chatter into actionable design inspiration.

**Problem:** Hobby‑Archivist communities struggle to surface and contextualize recurring motifs across time, leading to fragmented knowledge, duplicated effort, and missed opportunities for innovation.

**Solution:** Integrate a transformer‑based NLP pipeline with a lightweight graph database to auto‑extract motif names, era tags, and related themes from archived posts and PDFs. The bot presents curated pattern clusters, timeline visualizations, and exportable insights directly in community chat platforms, accelerating design innovation.

**Build scope:** 1‑week MVP: (1) Build a simple NLP script to scrape a small set of archived PDFs/posts and extract motif names and dates. (2) Store results in a local SQLite‑based graph schema. (3) Create a Slack bot that listens to a channel, responds with a ranked list of recurring motifs, and offers a link to a basic timeline chart. (4) Deploy on a free cloud tier.

Built entirely by an AI coding agent across discrete GitHub Actions build turns (spec §8) — no human-written code.

## Quick Start

### Prerequisites
- Python 3.11+
- (Optional) Slack App credentials for bot features

### Installation
```bash
# Clone and enter the repository
cd patternpedia

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration
Copy the example environment file and fill in your values:
```bash
cp .env.example .env
# Edit .env with your settings
```

Required environment variables:
- `PORT` — Server port (default: 3000)
- `DATABASE_URL` — SQLite database path (default: `sqlite:///patternpedia.db`)

Optional Slack integration:
- `SLACK_BOT_TOKEN` — Bot User OAuth Token (xoxb-...)
- `SLACK_SIGNING_SECRET` — Signing Secret from Slack App settings
- `SLACK_APP_TOKEN` — App-Level Token (xapp-...) for Socket Mode

### Running the Server
```bash
# Start the FastAPI server
python -m src.patternpedia.main

# Or with uvicorn directly
uvicorn src.patternpedia.main:app --host 0.0.0.0 --port 3000
```

The API will be available at `http://localhost:3000`

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/process` | Process text and extract motifs |
| GET | `/motifs/top` | Get top motifs by frequency |
| GET | `/motifs/{name}/timeline` | Get timeline for a motif |
| GET | `/motifs/{name}/related` | Get related motifs |

#### Example: Process Text
```bash
curl -X POST http://localhost:3000/process \
  -H "Content-Type: application/json" \
  -d '{
    "source": "test_channel",
    "content": "I love this Victorian lace pattern with feather and fan stitch!",
    "posted_at": "2024-01-15T10:00:00"
  }'
```

#### Example: Get Top Motifs
```bash
curl http://localhost:3000/motifs/top?limit=10
```

### Slack Bot Setup

1. Create a Slack App at https://api.slack.com/apps
2. Enable **Socket Mode** (Settings → Socket Mode)
3. Add Bot Token Scopes: `app_mentions:read`, `channels:history`, `chat:write`, `commands`
4. Subscribe to Event: `app_mention`
5. Add Slash Command: `/motifs`
6. Install to Workspace and copy credentials to `.env`
7. Run the server — Slack events will be received at `/slack/events` and `/slack/commands`

### Running Tests
```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=src/patternpedia
```

### Project Structure
```
src/patternpedia/
├── __init__.py
├── config.py          # Configuration management
├── database.py        # SQLite graph schema & queries
├── main.py            # FastAPI application & endpoints
├── nlp.py             # Motif extraction (keyword-based)
├── slack_bot.py       # Slack Bolt integration
tests/
├── conftest.py        # Pytest fixtures
├── test_api.py        # API endpoint tests
├── test_database.py   # Database tests
├── test_nlp.py        # NLP extraction tests
└── test_slack_bot.py  # Slack bot tests
```

### Development
```bash
# Run linting (if configured)
# ruff check src/ tests/

# Type checking (if configured)
# mypy src/
```

## License
MIT