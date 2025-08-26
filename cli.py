import argparse
import json

try:
	# When executed as a package module: python -m ai_log_classifier.cli
	from .classifier import categorize_logs, ALLOWED_CATEGORIES
except Exception:  # Fallback for running as a plain script: python cli.py
	from classifier import categorize_logs, ALLOWED_CATEGORIES


def main(argv=None) -> int:
	parser = argparse.ArgumentParser(
		description="Categorize Java web app error logs (single line or file) using local Ollama (llama3).",
	)
	parser.add_argument(
		"log_input",
		help="Either a single log line (quoted) or a path to a log file.",
	)
	parser.add_argument(
		"--model",
		default="llama3:latest",
		help="Ollama model name (default: llama3:latest)",
	)
	parser.add_argument(
		"--temperature",
		type=float,
		default=0.0,
		help="Sampling temperature (default: 0.0)",
	)
	parser.add_argument(
		"--json",
		action="store_true",
		help="Output raw JSON only",
	)
	parser.add_argument(
		"--summary",
		action="store_true",
		help="Show error count summary per category (dashboard-friendly)",
	)

	args = parser.parse_args(argv)

	results = categorize_logs(args.log_input, model=args.model, temperature=args.temperature)

	if args.summary:
		# Count errors per category
		category_counts = {}
		for category in ALLOWED_CATEGORIES:
			category_counts[category] = 0
		
		for item in results:
			category = item['category']
			category_counts[category] = category_counts.get(category, 0) + 1
		
		# Display summary
		print("Error Summary by Category:")
		print("=" * 40)
		total_errors = sum(category_counts.values())
		for category, count in category_counts.items():
			percentage = (count / total_errors * 100) if total_errors > 0 else 0
			print(f"{category:<20} {count:>3} ({percentage:5.1f}%)")
		print("=" * 40)
		print(f"Total Errors: {total_errors}")
		
		if args.json:
			# Return summary as JSON for dashboard consumption
			summary_data = {
				"summary": category_counts,
				"total_errors": total_errors,
				"details": results
			}
			print(json.dumps(summary_data, ensure_ascii=False))
	elif args.json:
		print(json.dumps(results, ensure_ascii=False))
	else:
		for item in results:
			print(f"Line:     {item['line']}")
			print(f"Category: {item['category']}")
			if item.get("reason"):
				print(f"Reason:   {item['reason']}")
			print("--------------------------------")

	return 0


if __name__ == "__main__":
	raise SystemExit(main())


