import json
from typing import Any

from lexer import Lexer
from parser import Parser
from ast_printer import ast_to_text


def run_pipeline(source: str) -> dict[str, Any]:
    lexer = Lexer(source)
    tokens, lexical_errors = lexer.tokenize()
    parser = Parser(tokens)
    ast, syntax_errors = parser.parse()
    ast_text = ast_to_text(ast)
    return {
        "original_source": source,
        "tokens": [token.to_dict() for token in tokens],
        "lexical_errors": [error.to_dict() for error in lexical_errors],
        "parsing_success": len(syntax_errors) == 0,
        "syntax_errors": [error.to_dict() for error in syntax_errors],
        "ast": ast.to_dict(),
        "ast_text": ast_text,
    }


def format_report(source: str) -> str:
    result = run_pipeline(source)
    lines = [
        "============================================================",
        "1. Original source program",
        "============================================================",
        result["original_source"],
        "",
        "============================================================",
        "2. Tokenized output",
        "============================================================",
    ]
    for token in result["tokens"]:
        lines.append(f"{token['line']:>4}:{token['column']:<4} "
                     f"{token['type']:<22} {token['lexeme']!r}")
    if result["lexical_errors"]:
        lines.append("Lexical errors:")
        for error in result["lexical_errors"]:
            lines.append(f"  [{error['code']}] {error['line']}:{error['column']} "
                         f"{error['message']} (found {error['lexeme']!r})")
    else:
        lines.append("Lexical errors: none")

    lines.extend([
        "",
        "============================================================",
        "3. Parsing results",
        "============================================================",
        "Status: SUCCESS" if result["parsing_success"] else "Status: FAILURE",
        f"Syntax errors: {len(result['syntax_errors'])}",
        "",
        "============================================================",
        "4. AST representation",
        "============================================================",
        result["ast_text"] if result["ast"]["statements"] else "(Empty or partial AST)",
        "",
        "============================================================",
        "5. Syntax errors",
        "============================================================",
    ])
    if result["syntax_errors"]:
        for error in result["syntax_errors"]:
            lines.append(f"[{error['code']}] {error['line']}:{error['column']} "
                         f"{error['message']}; expected {error['expected']}; "
                         f"found {error['found']!r}")
    else:
        lines.append("Syntax errors: none")
    return "\n".join(lines)
