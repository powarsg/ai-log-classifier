import json
import os
import urllib.request
import urllib.error
from typing import Dict, Tuple, List


ALLOWED_CATEGORIES = [
	"Application Error",
	"Database Error",
	"Network Error",
	"Unknown Error",
	"False Positive",
	"No Error",
]


def _build_base_url() -> str:
	return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")


def _build_prompt(log_line: str) -> str:
	categories_str = ", ".join(ALLOWED_CATEGORIES)
	return (
		"You are a precise log classifier. "
		"Classify the given Java web application error log line into one of the main categories: "
		f"{categories_str}.\n"
		"Output strict JSON with keys 'category' and 'reason'. "
		f"'category' must be exactly one of: {categories_str}. "
		"Be concise in 'reason'.\n"
		f"Log line: {log_line}"
	)


def _parse_response_text(text: str) -> Tuple[str, str]:
	try:
		data = json.loads(text)
		# OpenAI-compatible response
		choices = data.get("choices", [])
		if choices and "message" in choices[0]:
			content = choices[0]["message"].get("content", "{}")
		else:
			content = text
	except Exception:
		content = text

	# Now parse the model's content as JSON
	try:
		payload = json.loads(content)
		category = str(payload.get("category", "Unknown Error"))
		reason = str(payload.get("reason", ""))
	except Exception:
		category = "Unknown Error"
		reason = content.strip()

	if category not in ALLOWED_CATEGORIES:
		category = "Unknown Error"
	return category, reason


def _http_post(url: str, body: Dict, headers: Dict[str, str]) -> str:
	request_data = json.dumps(body).encode("utf-8")
	req = urllib.request.Request(url, data=request_data, headers=headers, method="POST")
	try:
		with urllib.request.urlopen(req, timeout=60) as resp:
			return resp.read().decode("utf-8")
	except urllib.error.HTTPError as e:
		return e.read().decode("utf-8")
	except Exception as e:
		return json.dumps({"error": str(e)})


def categorize_log_line(log_line: str, model: str = "llama3:latest", temperature: float = 0.0) -> Dict[str, str]:
	base_url = _build_base_url()
	url = f"{base_url}/chat/completions"

	system_msg = "You are a strict JSON-output classifier. Only output JSON, no prose."
	user_msg = _build_prompt(log_line)

	payload = {
		"model": model,
		"messages": [
			{"role": "system", "content": system_msg},
			{"role": "user", "content": user_msg},
		],
		"temperature": temperature,
	}
	# Ollama's OpenAI-compatible server generally accepts no auth; include a noauth token for compatibility
	headers = {
		"Content-Type": "application/json",
		"Authorization": f"Bearer {os.getenv('OLLAMA_API_KEY', 'ollama')}",
	}

	text = _http_post(url, payload, headers)
	category, reason = _parse_response_text(text)
	return {"category": category, "reason": reason}


def categorize_logs(
	log_input: str,
	model: str = "llama3:latest",
	temperature: float = 0.0,
) -> List[Dict[str, str]]:
	"""
	Classify either a single log line or every line in a log file.

	If `log_input` is a path to an existing file, this reads the file and
	classifies each non-empty line. Otherwise, treats `log_input` as a single
	log line.

	Returns a list of objects with keys: 'line', 'category', 'reason'.
	"""
	results: List[Dict[str, str]] = []

	if os.path.isfile(log_input):
		try:
			with open(log_input, "r", encoding="utf-8", errors="replace") as f:
				for raw_line in f:
					line = raw_line.rstrip("\n\r")
					if not line.strip():
						continue
					classified = categorize_log_line(line, model=model, temperature=temperature)
					results.append({
						"line": line,
						"category": classified.get("category", "Unknown Error"),
						"reason": classified.get("reason", ""),
					})
		except Exception as e:
			results.append({
				"line": f"<FILE_READ_ERROR: {log_input}>",
				"category": "Unknown Error",
				"reason": str(e),
			})
	else:
		classified = categorize_log_line(log_input, model=model, temperature=temperature)
		results.append({
			"line": log_input,
			"category": classified.get("category", "Unknown Error"),
			"reason": classified.get("reason", ""),
		})

	return results


