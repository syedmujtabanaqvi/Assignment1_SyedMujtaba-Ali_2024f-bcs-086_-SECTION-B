# Assignment #01 — Context-Aware Informal Programming Language Compiler (CAIPLC)

**Course:** CS-310T Compiler Construction (Fall 2026)  
**Program:** BS(CS)  
**Instructor:** Dr. Anam Akbar  
**Suggested filename:** `Assignment1_YourName_Roll number_Section.docx`

## Executive Summary

CAIPLC Phase 1 implements a complete compiler front-end for a conversational, abbreviated
beginner language. The implementation accepts informal phrases such as `Yo`, `Make`, `Plus`,
`If ... Then`, and `While ... Do`, while enforcing explicit block terminators and standard
expression precedence. The pipeline converts source text into tokens, diagnostics, a strongly
typed AST, an ASCII AST view, and JSON. It also recovers from lexical and syntax failures so
multiple errors can be reported in one run.

## 1. CCP Attribute Mapping

### D.4.1.1 — Conflicting Requirements

The central conflict is flexible conversational syntax versus deterministic parsing.
The resolution preserves informal keywords and both symbolic/phrase operators, but makes
statement structure explicit through `Then`, `Do`, `Repeat/Until`, and `End`. Keywords are
case-insensitive, identifiers are retained, and precedence is fixed by the grammar. This
prevents slang from changing the meaning according to incidental formatting.

### D.4.1.2 — Depth of Analysis

The project independently specifies the language dictionary, regular token rules, a complete
EBNF grammar, a recursive-descent parse plan, and a typed AST. No formal grammar is guessed
from parser behavior: parser precedence methods directly correspond to EBNF precedence levels.

### D.4.1.3 — Depth of Knowledge

The implementation applies regular scanning concepts, finite-state-style control for strings,
comments, numbers, symbols, and words, formal EBNF, LL-style recursive descent, panic-mode
diagnostics, and strongly typed AST construction.

### D.4.1.4 — Familiarity of Issues

The language addresses realistic beginner issues: inconsistent abbreviations, unknown keywords,
missing operands, malformed conditions, nested blocks, comments, unreadable punctuation, and
partially invalid programs.

### D.4.1.9 — Requirement Identification

Seven ambiguous requirements are identified in `spec/language_spec.md`, including statement
separators, typing, precedence, nested block grammar, keyword collisions, case sensitivity,
and comment syntax. Each entry states severity, risk, one functional requirement, and one
non-functional requirement.

## 2. Ambiguity and Requirements Analysis

The principal design decisions are:

1. **Statement separation:** whitespace is cosmetic, so semicolons are optional. This keeps
   beginner programs readable and remains deterministic because all block and expression forms
   have explicit boundaries.
2. **Typing:** declarations may omit initialization. Type inference and semantic validation are
   intentionally deferred to Phase 2.
3. **Precedence:** arithmetic and logical precedence follow conventional programming languages.
4. **Blocks:** explicit terminators avoid indentation ambiguity.
5. **Keyword collisions:** keywords are reserved in statement/operator positions; identifiers
   remain valid in expression positions. Context-aware unknown-word handling prevents breaking
   all expression identifiers.
6. **Case:** keywords are case-insensitive; identifier spelling is preserved.
7. **Comments:** line and block comments provide common conventions.

Functional and non-functional requirements are defined in [the language specification](../spec/language_spec.md).

## 3. Language Specification

The keyword dictionary contains more than fifteen forms. Mandatory constructs include `Yo`
(declaration), `Make` (assignment), `Plus`, `Minus`, `Times`, `Divide`, `Mod`, relational,
equality, logical, `Ask`, `Say`, `If`, `Else`, `While`, `Repeat`, `Until`, and `End`.

Declarations use `Yo name [= expression]`; assignments use `Make name = expression`.
I/O uses `Ask name` and `Say expression[, expression...]`. Blocks use explicit delimiters.
See `grammar/grammar.ebnf` and `spec/language_spec.md` for exact rules.

## 4. EBNF Grammar and Parsing Justification

The complete grammar is in `grammar/grammar.ebnf`. Expression levels are:

`Or → And → Equality → Comparison → Addition → Multiplication → Unary → Primary`

This is recursive descent/LL-compatible because each precedence level has a small left-factor
point and no left recursion. The parser's recursive functions mirror grammar non-terminals.
Nested `If` and loop nodes recurse through block parsing rather than flattening structure.

## 5. Lexer and Parser Architecture

### Lexer

`lexer.py` implements deterministic regex/DFA-style scanning: comments and whitespace are
ignored, strings/numbers/words/symbols are scanned with advance operations, and every token
retains source line and column. Lexical errors include code, lexeme, message, line, and column.
Scanning continues after an error. Unknown keyword recognition is conservative: a word with no
keyword match is diagnosed only when it appears at a statement boundary.

### Parser

`parser.py` is a documented recursive-descent parser. It parses declarations, assignments,
I/O, nested conditionals, nested while/repeat loops, and expression precedence. It returns
structured syntax errors and uses panic/synchronization recovery at statement/block keywords.
A malformed program therefore produces a partial AST and can continue to later declarations.

## 6. AST Design

The AST is strongly typed in `ast_nodes.py`. Key nodes are `Program`, `VarDecl`, `Assignment`,
`BinaryOp`, `UnaryOp`, `Literal`, `Identifier`, `InputStmt`, `OutputStmt`, `IfStmt`,
`WhileStmt`, `RepeatStmt`, `Block`, and `ErrorNode`. Every node uses dataclasses and
`to_dict()` support. `ast_printer.py` produces Unicode box-drawing ASCII trees and JSON export
is available through the pipeline and CLI.

## 7. Five Mandatory Pipeline Output Sections

Each run formats:

1. Original source program
2. Token stream and lexical errors
3. Parsing success/failure summary
4. ASCII AST or partial/error AST note
5. Syntax errors with line, column, expected form, and found token

The JSON view contains the same machine-readable source, tokens, errors, AST, and summary.

## 8. Complete Test Case Execution Matrix

| Test | Case | Source | Expected outcome | Automated assertion |
|---|---|---|---|---|
| 1 | Valid variable declaration | `Yo count = 10` | Tokenized and parsed | YO token, no errors, one AST statement |
| 2 | Unknown keyword | `Wut count = 10` | Lexical error | `LEX_UNKNOWN_KEYWORD` with lexeme `Wut` |
| 3 | Missing assignment operand | `Make count =` | Syntax error | Missing/invalid operand at EOF |
| 4 | Invalid conditional | `If score Greater 50` without `Then` | Syntax error | Expected `Then` |
| 5 | Nested conditional | Nested `If/Else/End` | Successfully parsed | Outer and inner `IfStmt` nodes |
| 6 | Valid loop | `While i Less 5 Do ... End` | Successfully parsed | `WhileStmt` AST |
| Extra 1 | Nested loops | Nested `While` blocks | Successfully parsed | Nested `WhileStmt` nodes |
| Extra 2 | Arithmetic precedence | `2 Plus 3 Times 4` | Root is Plus, right is Times | AST operator structure |
| Extra 3 | I/O | `Ask x`, `Say "value:", x` | Successfully parsed | `InputStmt` and `OutputStmt` nodes |
| Extra 4 | Multi-error recovery | Two missing assignments | Multiple syntax errors | At least two diagnostics |

Run:

```powershell
python -m unittest discover -s tests -p "test_cases.py"
python src/main.py --all-tests
```

## 9. Limitations

Phase 1 does not execute programs, type-check declarations, verify variable initialization,
resolve scope, or generate intermediate code. It cannot distinguish an unknown keyword from a
misspelled identifier at a statement boundary in every possible natural-language sentence.
Semantics, symbol tables, and code generation are intentionally excluded.

## 10. Future Work — Phase 2

Future phases should add:

- Symbol-table construction and lexical scope
- Static and inferred type checking
- Declaration initialization analysis
- Control-flow validation and unreachable-code diagnostics
- Semantic AST annotation
- Intermediate representation (three-address code or bytecode)
- Runtime support and optimized code generation
- IDE-style diagnostics and source ranges
