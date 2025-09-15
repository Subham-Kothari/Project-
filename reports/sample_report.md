# AI Code Review Report (sample)

## Input Code
See `sample_code/example.py`.

## Style (Flake8)
- Example file includes spacing and naming issues for demonstration.

## Formatting (Black)
- Black would reformat spacing around operators and commas.

## Complexity & Maintainability (Radon)
- Maintainability Index: ~60 (example)
- Complexity per block:
  - function add: CC=1 (A)
  - function factorial: CC=2 (A)
  - method Example.method: CC=5 (A)
- Raw: LOC≈30, LLOC≈20, SLOC≈20, Comments=1, Multi=0, Blank≈3

## Suggestions
- Address Flake8 warnings.
- Apply Black formatting.
- Consider simplifying branching in `Example.method` if it grows further.
