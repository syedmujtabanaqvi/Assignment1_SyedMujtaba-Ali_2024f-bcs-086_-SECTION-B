# CAIPLC Language Specification

## 1. Requirements Analysis

The following ambiguities are resolved for this compiler phase. The decisions favor
deterministic parsing while preserving conversational language forms.

| ID | Unspecified/ambiguous requirement | Severity | Ambiguity risk | Functional requirement | Non-functional requirement |
|---|---|---|---|---:|---|
| UR-1 | Statement separators: newline-only, semicolon-only, or both | High | Statements on adjacent lines could merge or be rejected inconsistently | Newlines and semicolon delimiters are accepted; a semicolon is optional | Recovery and line/column reporting remain stable at 10,000+ tokens |
| UR-2 | Variable initialization and typing | High | Beginners may omit a type or produce implicit/explicit type conflicts | `Yo name [= expr]` is valid; typing is deferred to Phase 2 | Declaration AST records an optional initializer, never silently infers here |
| UR-3 | Operator phrase precedence | High | Natural-language phrases could be read left-to-right | Standard precedence applies: not/unary, multiplicative, additive, comparison, equality, and, or | Grammar is table-driven in parser functions and documented in EBNF |
| UR-4 | Blocks and nested control structures | High | Informal indentation could be mistaken for structure | `If/Else/End`, `While/Do/End`, and `Repeat/Until` are explicit terminators | Nested depth must be retained by recursive AST nodes |
| UR-5 | Identifier and keyword collisions | Medium | A phrase such as `Make` could be used as a variable | Keywords are case-insensitive; identifiers may use letters, digits, and `_` and cannot be keyword values in keyword positions | Matching is deterministic and diagnostic text shows original lexeme |
| UR-6 | Case sensitivity | Medium | `YO`, `Yo`, and `yo` could mean different things | Keywords are case-insensitive; identifiers preserve case | Behavior is stated and tested consistently |
| UR-7 | Comments | Low | Comment placement might accidentally hide code | `//` runs to newline; `/* ... */` can span lines | Unterminated comments are lexical diagnostics |

## 2. Keyword and Phrase Dictionary

| Keyword/phrase | Token | Meaning |
|---|---|---|
| `Yo` | YO | Declare a variable |
| `Make` | MAKE | Assign a value |
| `Plus` | PLUS | Addition |
| `Minus` | MINUS | Subtraction |
| `Times` | TIMES | Multiplication |
| `Divide` / `Divide` | DIVIDE | Division |
| `Mod` | MOD | Modulo |
| `Equal` / `equals` / `==` | EQUAL | Equality |
| `Not Equal` / `!=` | NOT_EQUAL | Inequality |
| `Less` / `<` | LESS | Less-than |
| `Less Equal` / `<=` | LESS_EQUAL | Less-than-or-equal |
| `Greater` / `>` | GREATER | Greater-than |
| `Greater Equal` / `>=` | GREATER_EQUAL | Greater-than-or-equal |
| `And` / `and` | AND | Logical conjunction |
| `Or` / `or` | OR | Logical disjunction |
| `Not` / `not` | NOT | Logical or unary negation |
| `Ask` | ASK | Input statement |
| `Say` | SAY | Output statement |
| `If` | IF | Conditional start |
| `Then` | THEN | Then-block delimiter |
| `Else` | ELSE | Alternative branch |
| `While` | WHILE | Pre-test loop |
| `Do` | DO | While-body delimiter |
| `Repeat` | REPEAT | Post-test loop start |
| `Until` | UNTIL | Repeat-loop condition delimiter |
| `End` | END | Block terminator |
| `True` / `False` | TRUE/FALSE | Boolean literals |

At least fifteen informal forms are supported, including all explicitly mandated forms.

## 3. Lexical Rules

- Whitespace is ignored except for line tracking and line-oriented unknown-keyword detection.
- Comments: `//` and `/* ... */`.
- Integer: digits. Float: digits `.` digits.
- Strings: double or single quotes, with `\n`, `\t`, `\r`, `\\`, `\"`, and `\'` escapes.
- Boolean literals: `True` and `False`, case-insensitively.
- Operators: `+ - * / % = == != < <= > >=`; phrase forms are keywords.
- Punctuation: `()`, `,`, `;`.
- Identifiers: `[A-Za-z_][A-Za-z0-9_]*`.

Unknown words are not globally rejected as identifiers because identifiers are valid in expressions.
At a statement boundary, an unknown word becomes `LEX_UNKNOWN_KEYWORD`; unknown words after an
identifier/operator position remain identifiers. Invalid characters become `LEX_INVALID_CHAR`.

## 4. Syntax and Statements

### Declaration
```text
Yo name
Yo name = expression
```

### Assignment
```text
Make name = expression
```

### Input and output
```text
Ask name
Say expression
Say expression, expression
```

### Conditional
```text
If expression Then
    statements
Else
    statements
End
```

### While loop
```text
While expression Do
    statements
End
```

### Repeat loop
```text
Repeat
    statements
Until expression
```

## 5. Expressions

Precedence (highest to lowest):

1. primary and parentheses
2. unary `Not` and `-`
3. `Times`, `Divide`, `Mod`
4. `Plus`, `Minus`
5. relational operators
6. `Equal`, `Not Equal`
7. `And`
8. `Or`

## 6. Error Recovery

Lexical failures produce structured `LexicalError` records and scanning continues.
The parser records `SyntaxError` records with line, column, expected form, and found token.
Panic-mode recovery resynchronizes at statement or block boundaries (`Yo`, `Make`, `Ask`, `Say`,
`If`, `While`, `Repeat`, `Else`, `Until`, `End`, and EOF). A partial `Program` plus `ErrorNode`
instances is returned rather than a silent success or a process crash.
