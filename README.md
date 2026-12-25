# CAIPLC — Phase 1

Assignment #01, Complex Computing Problem, for CS-310T Compiler Construction (Fall 2026).
CAIPLC is a Context-Aware Informal Programming Language Compiler front-end that performs lexical
analysis, recursive-descent parsing, AST construction, and structured diagnostics.

## Architecture

```text
source text
    |
    v
[ Lexer / DFA-style scanner ] -- lexical errors
    |
    v
token stream
    |
    v
[ Recursive-descent parser ] -- syntax errors
    |
    v
[ Typed AST ]
    |
    +--> ASCII AST printer
    +--> JSON AST export
    +--> 5-section pipeline report
```

## Prerequisites

- Python 3.10 or newer
- No third-party dependencies
- Windows, Linux, or macOS

## Setup

From the project root:

```powershell
python -m unittest discover -s tests -p "test_cases.py"
python tests/test_cases.py
python src/main.py --file examples/valid_declaration.caiplc
python src/main.py --code "Yo x = 2 Plus 3"
python src/main.py --file examples/nested_conditional.caiplc --json
python src/main.py --all-tests
```

`pytest` is optional:

```powershell
pytest -q tests/test_cases.py
```

## Mandatory test commands

The suite in `tests/test_cases.py` contains Test 1 through Test 6 plus extra recovery/precedence/I/O tests:

```powershell
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_1_valid_variable_declaration
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_2_unknown_keyword
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_3_missing_assignment_operand
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_4_invalid_conditional_structure
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_5_nested_conditional
python -m unittest tests.test_cases.MandatoryAndAdditionalTests.test_6_valid_loop_structure
```

Batch mode scans all `examples/*.caiplc` files.

## Submission naming

- Folder: `Assignment1_YourNAME_Sec_Roll number`
- Document: `Assignment1_YourName_Roll number_Section.docx`
- PDF copy: `Assignment1_YourName_Roll number_Section.pdf`

## Project layout

- `spec/language_spec.md`: requirements and language reference
- `grammar/grammar.ebnf`: complete EBNF
- `src/`: lexer, parser, AST, pipeline, and CLI
- `examples/`: valid and invalid source fixtures
- `tests/`: mandatory and additional tests
- `report/technical_report.md`: publication-style report
