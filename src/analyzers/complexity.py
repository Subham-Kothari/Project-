import tempfile
import os
from typing import Any, Dict

from radon.complexity import cc_visit, cc_rank
from radon.metrics import mi_visit
from radon.raw import analyze as raw_analyze


def _write_temp_file(code: str) -> str:
	fd, path = tempfile.mkstemp(suffix=".py", text=True)
	with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
		f.write(code)
	return path


def analyze_complexity(code: str) -> Dict[str, Any]:
	path = _write_temp_file(code)
	try:
		# Maintainability Index
		try:
			mi = mi_visit(code, multi=True)
		except Exception:
			mi = 0.0

		# Cyclomatic Complexity
		items = []
		try:
			for block in cc_visit(code):
				items.append({
					"type": block.kind,
					"name": block.name,
					"lineno": int(block.lineno),
					"complexity": int(block.complexity),
					"rank": cc_rank(block.complexity),
				})
		except Exception:
			items = []

		# Raw metrics
		try:
			with open(path, "r", encoding="utf-8", errors="replace") as f:
				raw_text = f.read()
			raw_result = raw_analyze(raw_text)
			raw = {
				"loc": int(raw_result.loc),
				"lloc": int(raw_result.lloc),
				"sloc": int(raw_result.sloc),
				"comments": int(raw_result.comments),
				"multi": int(raw_result.multi),
				"blank": int(raw_result.blank),
			}
		except Exception:
			raw = {"loc": 0, "lloc": 0, "sloc": 0, "comments": 0, "multi": 0, "blank": 0}

		return {
			"maintainability_index": float(mi),
			"complexity_items": items,
			"raw": raw,
		}
	finally:
		try:
			os.remove(path)
		except OSError:
			pass
