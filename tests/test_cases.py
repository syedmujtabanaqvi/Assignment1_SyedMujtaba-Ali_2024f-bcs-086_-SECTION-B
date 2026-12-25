import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from lexer import Lexer
from parser import Parser
from pipeline import run_pipeline
from ast_nodes import WhileStmt, IfStmt
from tokens import TokenType


class MandatoryAndAdditionalTests(unittest.TestCase):
    def lex_parse(self, source):
        lexer = Lexer(source)
        tokens, lex_errors = lexer.tokenize()
        ast, syntax_errors = Parser(tokens).parse()
        return tokens, lex_errors, ast, syntax_errors

    def test_1_valid_variable_declaration(self):
        tokens, lex_errors, ast, syntax_errors = self.lex_parse("Yo count = 10")
        self.assertIn(TokenType.YO, [t.type for t in tokens])
        self.assertEqual(lex_errors, [])
        self.assertEqual(syntax_errors, [])
        self.assertEqual(len(ast.statements), 1)

    def test_2_unknown_keyword(self):
        tokens, lex_errors, ast, syntax_errors = self.lex_parse("Wut count = 10")
        self.assertTrue(any(error.code == "LEX_UNKNOWN_KEYWORD" for error in lex_errors))
        self.assertIn("Wut", [error.lexeme for error in lex_errors])

    def test_3_missing_assignment_operand(self):
        _, _, ast, syntax_errors = self.lex_parse("Make count =")
        self.assertGreaterEqual(len(syntax_errors), 1)
        self.assertIn("operand", syntax_errors[0].message.lower())

    def test_4_invalid_conditional_structure(self):
        _, _, ast, syntax_errors = self.lex_parse(
            'If score Greater 50\nSay "pass"\nEnd'
        )
        self.assertGreaterEqual(len(syntax_errors), 1)
        self.assertTrue(any("Then" in error.expected for error in syntax_errors))

    def test_5_nested_conditional(self):
        _, lex_errors, ast, syntax_errors = self.lex_parse(
            'Yo score = 85\n'
            'If score GreaterEqual 80 Then\n'
            'If score Greater 90 Then\nSay "great"\nElse\nSay "good"\nEnd\n'
            'Else\nSay "fail"\nEnd'
        )
        self.assertEqual(lex_errors, [])
        self.assertEqual(syntax_errors, [])
        self.assertTrue(any(isinstance(node, IfStmt) for node in ast.statements))
        outer = next(node for node in ast.statements if isinstance(node, IfStmt))
        self.assertTrue(any(isinstance(node, IfStmt)
                            for node in outer.then_branch.statements))

    def test_6_valid_loop_structure(self):
        _, lex_errors, ast, syntax_errors = self.lex_parse(
            "Yo i = 0\nWhile i Less 5 Do\nMake i = i Plus 1\nEnd"
        )
        self.assertEqual(lex_errors, [])
        self.assertEqual(syntax_errors, [])
        self.assertTrue(any(isinstance(node, WhileStmt) for node in ast.statements))

    def test_nested_loops(self):
        _, lex_errors, ast, syntax_errors = self.lex_parse(
            "Yo i = 0\nWhile i Less 3 Do\n"
            "Yo j = 0\nWhile j Less 2 Do\nMake j = j Plus 1\nEnd\n"
            "Make i = i Plus 1\nEnd"
        )
        self.assertEqual(lex_errors, [])
        self.assertEqual(syntax_errors, [])
        outer = next(node for node in ast.statements if isinstance(node, WhileStmt))
        self.assertTrue(any(isinstance(node, WhileStmt)
                            for node in outer.body.statements))

    def test_arithmetic_precedence(self):
        _, _, ast, syntax_errors = self.lex_parse(
            "Yo result = 2 Plus 3 Times 4"
        )
        self.assertEqual(syntax_errors, [])
        decl = ast.statements[0]
        self.assertEqual(decl.initializer.operator, "+")
        self.assertEqual(decl.initializer.right.operator, "*")

    def test_io_statements(self):
        _, _, ast, syntax_errors = self.lex_parse(
            'Yo x = 0\nAsk x\nSay "value:", x'
        )
        self.assertEqual(syntax_errors, [])
        names = [type(node).__name__ for node in ast.statements]
        self.assertIn("InputStmt", names)
        self.assertIn("OutputStmt", names)

    def test_multi_error_recovery(self):
        _, _, ast, syntax_errors = self.lex_parse(
            "Make a =\nMake b =\nYo c = 3"
        )
        self.assertGreaterEqual(len(syntax_errors), 2)


if __name__ == "__main__":
    unittest.main()
