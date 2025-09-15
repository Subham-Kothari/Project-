import os
import datetime
from typing import Dict, Any


def build_markdown_report(code: str, style_result: Dict[str, Any], black_result: Dict[str, Any], radon_result: Dict[str, Any]) -> str:
	lines = []
	lines.append(f"# AI Code Review Report ({datetime.datetime.now().isoformat(timespec='seconds')})")
	lines.append("")
	lines.append("## Input Code")
	lines.append("```python")
	lines.append(code)
	lines.append("```")
	lines.append("")

	lines.append("## Style (Flake8)")
	if not style_result.get("errors"):
		lines.append("No Flake8 issues found.")
	else:
		for e in style_result["errors"]:
			lines.append(f"- Line {e['line']}, Col {e['column']}: {e['code']} {e['message']}")
	lines.append("")

	lines.append("## Formatting (Black)")
	if black_result.get("changed"):
		lines.append("Black would reformat the code.")
		lines.append("")
		lines.append("### Before")
		lines.append("```python")
		lines.append(black_result.get("before", ""))
		lines.append("```")
		lines.append("")
		lines.append("### After")
		lines.append("```python")
		lines.append(black_result.get("after", ""))
		lines.append("```")
	else:
		lines.append("Black would make no changes.")
	lines.append("")

	lines.append("## Complexity & Maintainability (Radon)")
	lines.append(f"- Maintainability Index: {radon_result.get('maintainability_index', 0):.2f}")
	lines.append("- Complexity per block:")
	if not radon_result.get("complexity_items"):
		lines.append("  - No functions/classes found.")
	else:
		for item in radon_result["complexity_items"]:
			lines.append(
				f"  - {item['type']} {item['name']} (line {item['lineno']}): CC={item['complexity']} ({item['rank']})"
			)
	raw = radon_result.get("raw", {})
	lines.append(
		f"- Raw: LOC={raw.get('loc', 0)}, LLOC={raw.get('lloc', 0)}, SLOC={raw.get('sloc', 0)}, Comments={raw.get('comments', 0)}, Multi={raw.get('multi', 0)}, Blank={raw.get('blank', 0)}"
	)
	lines.append("")

	# Suggestions
	suggestions = []
	if style_result.get("errors"):
		suggestions.append("Address Flake8 issues.")
	if black_result.get("changed"):
		suggestions.append("Apply Black formatting.")
	mi = radon_result.get("maintainability_index", 0)
	if mi < 65:
		suggestions.append("Refactor to improve maintainability (MI < 65).")
	for item in radon_result.get("complexity_items", []):
		if item.get("complexity", 0) >= 10:
			suggestions.append(
				f"Reduce cyclomatic complexity in {item['type']} {item['name']} (CC {item['complexity']}, rank {item['rank']})."
			)
	lines.append("## Suggestions")
	if suggestions:
		for s in suggestions:
			lines.append(f"- {s}")
	else:
		lines.append("- No major issues found.")

	return "\n".join(lines)


def save_report_file(markdown_text: str, file_name: str) -> str:
	reports_dir = os.path.join(os.getcwd(), "reports")
	os.makedirs(reports_dir, exist_ok=True)
	path = os.path.join(reports_dir, file_name)
	with open(path, "w", encoding="utf-8") as f:
		f.write(markdown_text)
	return path
