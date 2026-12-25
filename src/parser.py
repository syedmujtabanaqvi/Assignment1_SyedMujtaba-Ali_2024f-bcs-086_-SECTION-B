from dataclasses import dataclass, asdict
from typing import Iterable

from ast_nodes import (
    Assignment, BinaryOp, Block, ErrorNode, Identifier, IfStmt, InputStmt,
    Literal, OutputStmt, Program, RepeatStmt, UnaryOp, VarDecl, WhileStmt,
)
from tokens import Token, TokenType


@dataclass(frozen=True)
class SyntaxError:
    line: int
    column: int
    message: str
    expected: str
    found: str
    code: str = "SYN_ERROR"

    def to_dict(self) -> dict:
        return asdict(self)


class Parser:
    """Recursive-descent parser for the LL(1) informal EBNF.

    Recursive descent matches the small, phrase-oriented language naturally and
    retains exact source locations for expected-vs-found diagnostics.
    """

    def __init__(self, tokens: Iterable[Token]) -> None:
        self.tokens = [token for token in tokens if token.type != TokenType.INVALID]
        self.position = 0
        self.errors: list[SyntaxError] = []

    def _current(self) -> Token:
        return self.tokens[self.position] if self.position < len(self.tokens) else \
            Token(TokenType.EOF, "", 1, 1)

    def _check(self, *types: str) -> bool:
        return self._current().type in types

    def _advance(self) -> Token:
        token = self._current()
        if not self._check(TokenType.EOF):
            self.position += 1
        return token

    def _match(self, *types: str) -> Token | None:
        if self._check(*types):
            return self._advance()
        return None

    def _consume(self, token_type: str, expected: str) -> Token:
        token = self._current()
        if token.type == token_type:
            return self._advance()
        self.errors.append(SyntaxError(
            token.line, token.column,
            f"Expected {expected}",
            expected, token.lexeme or "end of file",
        ))
        return token

    def parse(self) -> tuple[Program, list[SyntaxError]]:
        statements: list[object] = []
        while not self._check(TokenType.EOF):
            if self._check(TokenType.SEMICOLON):
                self._advance()
                continue
            try:
                statements.append(self._parse_statement())
            except _PanicMode:
                self._synchronize()
        return Program(statements), self.errors

    def _parse_statement(self):
        if self._check(TokenType.YO):
            return self._parse_declaration()
        if self._check(TokenType.MAKE):
            return self._parse_assignment()
        if self._check(TokenType.ASK):
            return self._parse_input()
        if self._check(TokenType.SAY):
            return self._parse_output()
        if self._check(TokenType.IF):
            return self._parse_if()
        if self._check(TokenType.WHILE):
            return self._parse_while()
        if self._check(TokenType.REPEAT):
            return self._parse_repeat()

        token = self._current()
        self.errors.append(SyntaxError(
            token.line, token.column,
            "Expected a statement",
            "Yo, Make, Ask, Say, If, While, or Repeat",
            token.lexeme or "end of file",
        ))
        self._advance()
        return ErrorNode("Invalid statement", token.line, token.column)

    def _parse_declaration(self) -> VarDecl:
        self._advance()
        name = self._consume(TokenType.IDENTIFIER, "identifier")
        initializer = None
        if self._match(TokenType.ASSIGN, TokenType.EQUAL_SYMBOL):
            initializer = self._parse_expression()
        elif self._check(TokenType.SEMICOLON, TokenType.YO, TokenType.MAKE,
                         TokenType.ASK, TokenType.SAY, TokenType.IF, TokenType.WHILE,
                         TokenType.REPEAT, TokenType.END, TokenType.ELSE, TokenType.UNTIL,
                         TokenType.EOF):
            pass
        else:
            token = self._current()
            self.errors.append(SyntaxError(token.line, token.column,
                                           "Declaration needs an optional '=' followed by an expression",
                                           "'=' or statement boundary", token.lexeme))
            initializer = self._recover_expression()
        self._match(TokenType.SEMICOLON)
        return VarDecl(name.lexeme, initializer)

    def _parse_assignment(self) -> Assignment:
        self._advance()
        name = self._consume(TokenType.IDENTIFIER, "identifier")
        if not self._match(TokenType.ASSIGN, TokenType.EQUAL_SYMBOL):
            token = self._current()
            self.errors.append(SyntaxError(token.line, token.column,
                                           "Assignment requires '='",
                                           "'='", token.lexeme or "end of file"))
        value = self._parse_expression()
        self._match(TokenType.SEMICOLON)
        return Assignment(name.lexeme, value)

    def _parse_input(self) -> InputStmt:
        self._advance()
        name = self._consume(TokenType.IDENTIFIER, "variable identifier")
        prompt = None
        self._match(TokenType.COMMA)
        self._match(TokenType.SEMICOLON)
        return InputStmt(name.lexeme, prompt)

    def _parse_output(self) -> OutputStmt:
        self._advance()
        expressions = [self._parse_expression()]
        while self._match(TokenType.COMMA):
            expressions.append(self._parse_expression())
        self._match(TokenType.SEMICOLON)
        return OutputStmt(expressions)

    def _parse_if(self) -> IfStmt:
        self._advance()
        condition = self._parse_expression()
        if not self._match(TokenType.THEN):
            token = self._current()
            self.errors.append(SyntaxError(
                token.line, token.column, "Conditional structure requires 'Then'",
                "Then", token.lexeme or "end of file",
            ))
        then_branch = self._parse_block_until(TokenType.ELSE, TokenType.END)
        else_branch = None
        if self._match(TokenType.ELSE):
            else_branch = self._parse_block_until(TokenType.END)
        self._consume(TokenType.END, "End")
        return IfStmt(condition, then_branch, else_branch)

    def _parse_while(self) -> WhileStmt:
        self._advance()
        condition = self._parse_expression()
        if not self._match(TokenType.DO):
            token = self._current()
            self.errors.append(SyntaxError(token.line, token.column,
                                           "While loop requires 'Do'",
                                           "Do", token.lexeme or "end of file"))
        body = self._parse_block_until(TokenType.END)
        self._consume(TokenType.END, "End")
        return WhileStmt(condition, body)

    def _parse_repeat(self) -> RepeatStmt:
        self._advance()
        body = self._parse_block_until(TokenType.UNTIL)
        self._consume(TokenType.UNTIL, "Until")
        condition = self._parse_expression()
        self._match(TokenType.SEMICOLON)
        return RepeatStmt(body, condition)

    def _parse_block_until(self, *terminators: str) -> Block:
        statements: list[object] = []
        while not self._check(*terminators, TokenType.EOF):
            if self._check(TokenType.SEMICOLON):
                self._advance()
                continue
            try:
                statements.append(self._parse_statement())
            except _PanicMode:
                self._synchronize()
        if self._check(TokenType.EOF):
            token = self._current()
            names = ", ".join(terminators)
            self.errors.append(SyntaxError(token.line, token.column,
                                           f"Missing block terminator",
                                           names or "End", "end of file"))
        return Block(statements)

    def _parse_expression(self):
        return self._parse_or()

    def _parse_or(self):
        left = self._parse_and()
        while self._match(TokenType.OR):
            right = self._parse_and()
            left = BinaryOp("or", left, right)
        return left

    def _parse_and(self):
        left = self._parse_equality()
        while self._match(TokenType.AND):
            right = self._parse_equality()
            left = BinaryOp("and", left, right)
        return left

    def _parse_equality(self):
        left = self._parse_comparison()
        while True:
            operator = None
            if self._match(TokenType.EQUAL, TokenType.EQUAL_SYMBOL):
                operator = "=="
            elif self._match(TokenType.NOT_EQUAL, TokenType.NOT_EQUAL_SYMBOL):
                operator = "!="
            if operator is None:
                break
            right = self._parse_comparison()
            left = BinaryOp(operator, left, right)
        return left

    def _parse_comparison(self):
        left = self._parse_addition()
        while True:
            operator = None
            if self._match(TokenType.LESS, TokenType.LESS_SYMBOL):
                operator = "<"
            elif self._match(TokenType.LESS_EQUAL, TokenType.LESS_EQUAL_SYMBOL):
                operator = "<="
            elif self._match(TokenType.GREATER, TokenType.GREATER_SYMBOL):
                operator = ">"
            elif self._match(TokenType.GREATER_EQUAL, TokenType.GREATER_EQUAL_SYMBOL):
                operator = ">="
            if operator is None:
                break
            right = self._parse_addition()
            left = BinaryOp(operator, left, right)
        return left

    def _parse_addition(self):
        left = self._parse_multiplication()
        while True:
            operator = None
            if self._match(TokenType.PLUS, TokenType.PLUS_SYMBOL):
                operator = "+"
            elif self._match(TokenType.MINUS, TokenType.MINUS_SYMBOL):
                operator = "-"
            if operator is None:
                break
            right = self._parse_multiplication()
            left = BinaryOp(operator, left, right)
        return left

    def _parse_multiplication(self):
        left = self._parse_unary()
        while True:
            operator = None
            if self._match(TokenType.TIMES, TokenType.TIMES_SYMBOL):
                operator = "*"
            elif self._match(TokenType.DIVIDE, TokenType.DIVIDE_SYMBOL):
                operator = "/"
            elif self._match(TokenType.MOD, TokenType.MOD_SYMBOL):
                operator = "%"
            if operator is None:
                break
            right = self._parse_unary()
            left = BinaryOp(operator, left, right)
        return left

    def _parse_unary(self):
        if self._match(TokenType.NOT, TokenType.MINUS, TokenType.MINUS_SYMBOL):
            operator = "-"
            token = self.tokens[self.position - 1]
            if token.type == TokenType.NOT:
                operator = "not"
            return UnaryOp(operator, self._parse_unary())
        return self._parse_primary()

    def _parse_primary(self):
        boundary_types = (
            TokenType.EOF, TokenType.SEMICOLON, TokenType.YO,
            TokenType.MAKE, TokenType.ASK, TokenType.SAY,
            TokenType.IF, TokenType.WHILE, TokenType.REPEAT,
            TokenType.ELSE, TokenType.END, TokenType.UNTIL,
            TokenType.THEN, TokenType.DO,
        )
        if self._check(*boundary_types):
            token = self._current()
            self.errors.append(SyntaxError(
                token.line, token.column,
                "Missing or invalid expression operand",
                "literal, identifier, unary expression, or '(' expression ')'",
                token.lexeme or "end of file",
            ))
            raise _PanicMode()

        token = self._advance()
        if token.type == TokenType.INTEGER:
            return Literal(int(token.lexeme), "integer")
        if token.type == TokenType.FLOAT:
            return Literal(float(token.lexeme), "float")
        if token.type == TokenType.STRING:
            return Literal(token.lexeme, "string")
        if token.type == TokenType.TRUE:
            return Literal(True, "boolean")
        if token.type == TokenType.FALSE:
            return Literal(False, "boolean")
        if token.type == TokenType.IDENTIFIER:
            return Identifier(token.lexeme)
        if token.type == TokenType.LPAREN:
            expression = self._parse_expression()
            self._consume(TokenType.RPAREN, "')'")
            return expression

        if token.type in (TokenType.EOF, TokenType.SEMICOLON, TokenType.YO,
                          TokenType.MAKE, TokenType.ASK, TokenType.SAY,
                          TokenType.IF, TokenType.WHILE, TokenType.REPEAT,
                          TokenType.ELSE, TokenType.END, TokenType.UNTIL,
                          TokenType.THEN, TokenType.DO):
            self.errors.append(SyntaxError(
                token.line, token.column,
                "Missing or invalid expression operand",
                "literal, identifier, unary expression, or '(' expression ')'",
                token.lexeme or "end of file",
            ))
            raise _PanicMode()
        self.errors.append(SyntaxError(
            token.line, token.column,
            "Missing or invalid expression operand",
            "literal, identifier, unary expression, or '(' expression ')'",
            token.lexeme or "end of file",
        ))
        raise _PanicMode()

    def _recover_expression(self):
        if self._check(TokenType.SEMICOLON, TokenType.EOF):
            return None
        token = self._advance()
        return ErrorNode("Recovered expression", token.line, token.column)

    def _synchronize(self) -> None:
        starters = (TokenType.YO, TokenType.MAKE, TokenType.ASK, TokenType.SAY,
                    TokenType.IF, TokenType.WHILE, TokenType.REPEAT,
                    TokenType.ELSE, TokenType.END, TokenType.UNTIL)
        while not self._check(TokenType.EOF):
            if self._check(*starters):
                return
            self._advance()


class _PanicMode(Exception):
    pass
