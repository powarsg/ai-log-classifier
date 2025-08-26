# AI-log-classifier (Any application errors)

Classify application error logs into one of the following category with reason :
- Application Error
- Database Error
- Network Error
- Unknown Error
- False Positive
- No Error

Backed by a local Ollama LLM (llama3 family) via OpenAI-compatible API.

## Prerequisites

- macOS with Ollama installed

### Install Ollama locally

Follow these steps to install Ollama on your Mac:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

After installation, start the Ollama server:

```bash
ollama serve
```

Then, pull the required model (e.g., llama3.1):

```bash
ollama pull llama3
```

- Ollama server running (`ollama serve`) and a model available, e.g. `ollama pull llama3.1`
- Python 3.9+

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment (optional)

- `OLLAMA_BASE_URL` (default: `http://localhost:11434/v1`)
- `OLLAMA_API_KEY`   (default: `ollama`)

## Usage

Basic CLI usage:

You can now run it directly as a normal Python script:

```bash
python cli.py "java.sql.SQLException: timeout when querying orders"
```

Or via a simple entry point file:

```bash
python main.py "org.apache.http.conn.ConnectTimeoutException: connection timed out"
```

Sample output:

```
Category: Database error
Reason:   Mentions SQLException and querying the database; indicates DB timeout.
```

JSON output:

```bash
python cli.py --json "org.apache.http.conn.ConnectTimeoutException: connection timed out"
```

```json
{"category": "Network error", "reason": "ConnectTimeoutException indicates network connectivity timeout."}
```

### Summary for Dashboard

Get error counts per category:

```bash
python cli.py --summary logfile.txt
```

Sample output:
```
Error Summary by Category:
========================================
Application Error        15 ( 30.0%)
Database Error           12 ( 24.0%)
Network Error             8 ( 16.0%)
Unknown Error             5 ( 10.0%)
False Positive            7 ( 14.0%)
No Error                  3 (  6.0%)
========================================
Total Errors: 50
```

For JSON dashboard data:
```bash
python cli.py --summary --json logfile.txt
```

## Library usage

```python
from ai_log_classifier.classifier import categorize_log_line

result = categorize_log_line("NullPointerException at com.example.service.UserService.getUser(UserService.java:42)")
print(result)
# {'category': 'Application error', 'reason': 'NullPointerException in app service layer suggests application bug.'}
```

## Model note

By default the CLI uses `llama3:latest`. You can switch to any installed Ollama model:

```bash
python cli.py --model llama3.2:1b "SocketTimeoutException while calling external API"
```

## Troubleshooting

- If you get connection errors, ensure the Ollama server is running and that `OLLAMA_BASE_URL` points to `.../v1`.
- If outputs are not JSON, the tool falls back to `Unknown error` with the raw text as the reason.
