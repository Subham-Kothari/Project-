import tempfile
import os
import subprocess
from typing import Any, Dict, List

from black import format_str, FileMode


def _write_temp_file(code: str) -> str:
	fd, path = tempfile.mkstemp(suffix=".py", text=True)
	with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
		f.write(code)
	return path


def _parse_flake8_output(output: str) -> List[Dict[str, Any]]:
	errors: List[Dict[str, Any]] = []
	for line in output.splitlines():
		line = line.strip()
		if not line:
			continue
		# Expect format: row|col|code|text
		parts = line.split("|", 3)
		if len(parts) != 4:
			# fallback: try default flake8 format: filename:line:col: code message
			try:
				_, row, col, rest = line.split(":", 3)
				row = row.strip()
				col = col.strip()
				rest = rest.strip()
				code, message = rest.split(" ", 1)
				errors.append({
					"line": int(row),
					"column": int(col),
					"code": code.strip(),
					"message": message.strip(),
				})
			except Exception:
				continue
			continue
		row, col, code, text = parts
		try:
			errors.append({
				"line": int(row),
				"column": int(col),
				"code": code.strip(),
				"message": text.strip(),
			})
		except Exception:
			continue
	return sorted(errors, key=lambda e: (e["line"], e["column"]))


def analyze_with_flake8(code: str) -> Dict[str, Any]:
	path = _write_temp_file(code)
	try:
		# Use python -m flake8 to avoid PATH issues; stable formatter for parsing
		cmd = [
			"python",
			"-m",
			"flake8",
			path,
			"--format=%(row)d|%(col)d|%(code)s|%(text)s",
		]
		try:
			proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
			stdout = proc.stdout or ""
			errors = _parse_flake8_output(stdout)
		except Exception:
			errors = []
		return {"errors": errors}
	finally:
		try:
			os.remove(path)
		except OSError:
			pass


def black_format_preview(code: str) -> Dict[str, Any]:
	try:
		formatted = format_str(code, mode=FileMode())
	except Exception:
		# If Black fails (e.g., syntax error), just return original
		return {"changed": False, "before": code, "after": code}

	changed = formatted != code
	return {"changed": changed, "before": code, "after": formatted}
