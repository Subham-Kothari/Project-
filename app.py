import io
import os
import textwrap
import datetime
from typing import Tuple, Dict, Any

import streamlit as st

from src.analyzers.style import analyze_with_flake8, black_format_preview
from src.analyzers.complexity import analyze_complexity
from src.report import build_markdown_report, save_report_file

APP_TITLE = "AI Code Reviewer"


def ensure_reports_dir() -> str:
	reports_dir = os.path.join(os.getcwd(), "reports")
	os.makedirs(reports_dir, exist_ok=True)
	return reports_dir


def get_input_code() -> str:
	st.subheader("Input Code")
	code = st.session_state.get("input_code", "")

	upload_col, paste_col = st.columns(2)

	with upload_col:
		uploaded = st.file_uploader("Upload a .py file", type=["py"], key="uploader")
		if uploaded is not None:
			code = uploaded.read().decode("utf-8", errors="replace")

	with paste_col:
		code = st.text_area(
			"Or paste Python code here",
			value=code,
			height=260,
			key="code_text_area",
		)

	st.session_state["input_code"] = code
	return code


def run_analysis(code: str) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
	style_result = analyze_with_flake8(code)
	black_result = black_format_preview(code)
	radon_result = analyze_complexity(code)
	return style_result, black_result, radon_result


def show_results(style_result: Dict[str, Any], black_result: Dict[str, Any], radon_result: Dict[str, Any]):
	st.subheader("Analysis Results")

	with st.expander("Style (Flake8)", expanded=True):
		if not style_result["errors"]:
			st.success("No Flake8 issues found.")
		else:
			for issue in style_result["errors"]:
				st.write(f"Line {issue['line']}, Col {issue['column']}: {issue['code']} {issue['message']}")

	with st.expander("Formatting Preview (Black)", expanded=True):
		if black_result["changed"]:
			before, after = black_result["before"], black_result["after"]
			st.write("Before:")
			st.code(before, language="python")
			st.write("After (Black):")
			st.code(after, language="python")
		else:
			st.info("Black would make no changes.")
			st.code(black_result["before"], language="python")

	with st.expander("Complexity & Maintainability (Radon)", expanded=True):
		st.write("Maintainability Index (higher is better):")
		st.metric("MI", f"{radon_result['maintainability_index']:.2f}")

		st.write("Cyclomatic Complexity per block:")
		if not radon_result["complexity_items"]:
			st.info("No functions/classes found.")
		else:
			for item in radon_result["complexity_items"]:
				st.write(
					f"{item['type']} {item['name']} (line {item['lineno']}): CC={item['complexity']} ({item['rank']})"
				)

		st.write("Raw metrics:")
		raw = radon_result["raw"]
		st.write(
			f"LOC={raw['loc']}, LLOC={raw['lloc']}, SLOC={raw['sloc']}, Comments={raw['comments']}, Multi={raw['multi']}, Blank={raw['blank']}"
		)


def show_suggestions(style_result: Dict[str, Any], black_result: Dict[str, Any], radon_result: Dict[str, Any]):
	st.subheader("Suggestions")

	suggestions = []

	if style_result["errors"]:
		suggestions.append("Address Flake8 issues (errors, warnings, and styling violations).")

	if black_result["changed"]:
		suggestions.append("Apply Black formatting to standardize code style.")

	mi = radon_result["maintainability_index"]
	if mi < 65:
		suggestions.append("Refactor to improve maintainability (MI < 65).")

	for item in radon_result["complexity_items"]:
		if item["complexity"] >= 10:
			suggestions.append(
				f"Reduce cyclomatic complexity in {item['type']} {item['name']} (CC {item['complexity']}, rank {item['rank']})."
			)

	if not suggestions:
		st.success("Great job! No major issues found.")
	else:
		for s in suggestions:
			st.write(f"- {s}")


def show_report_export(code: str, style_result: Dict[str, Any], black_result: Dict[str, Any], radon_result: Dict[str, Any]):
	st.subheader("Export Report")
	timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
	report_md = build_markdown_report(code, style_result, black_result, radon_result)
	default_name = f"ai-code-review-{timestamp}.md"

	st.download_button(
		label="Download Markdown Report",
		data=report_md.encode("utf-8"),
		file_name=default_name,
		mime="text/markdown",
	)

	if st.button("Save to reports/ folder"):
		ensure_reports_dir()
		saved_path = save_report_file(report_md, default_name)
		st.success(f"Saved report to {saved_path}")


def main():
	st.set_page_config(page_title=APP_TITLE, page_icon="🧠", layout="wide")
	st.title(APP_TITLE)
	st.caption("Analyze and improve code quality automatically.")

	with st.sidebar:
		st.header("Mini Guide")
		st.markdown(
			textwrap.dedent(
				"""
				1. Accept code input via UI or upload
				2. Analyze style using flake8 and black
				3. Measure complexity with radon
				4. Summarize improvements needed
				5. Display before/after suggestions
				6. Export a report
				"""
			)
		)
		if st.button("Load sample code"):
			sample_path = os.path.join("sample_code", "example.py")
			try:
				with open(sample_path, "r", encoding="utf-8") as f:
					st.session_state["input_code"] = f.read()
			except FileNotFoundError:
				st.warning("Sample code not found.")

	code = get_input_code()

	if st.button("Run Analysis", type="primary"):
		if not code.strip():
			st.warning("Please provide some Python code.")
		else:
			with st.spinner("Running analyzers..."):
				style_result, black_result, radon_result = run_analysis(code)
			show_results(style_result, black_result, radon_result)
			show_suggestions(style_result, black_result, radon_result)
			show_report_export(code, style_result, black_result, radon_result)


if __name__ == "__main__":
	main()
