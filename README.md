# AI Code Reviewer

Analyze and improve Python code quality automatically using Streamlit, Flake8, Black, and Radon.

## Features
- Accept code via paste or file upload
- Style issues with Flake8
- Formatting preview with Black (before vs after)
- Complexity and maintainability with Radon
- Suggestions summary
- Export Markdown report (download + save to `reports/`)

## Quickstart
1. Create and activate a virtual environment (recommended).
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Run the app:
```bash
streamlit run app.py
```

## Notes
- Analysis runs on the provided code snippet. For multi-file projects, paste representative files or run multiple times.
- Reports are saved in `reports/` and can also be downloaded directly.

## License
MIT
