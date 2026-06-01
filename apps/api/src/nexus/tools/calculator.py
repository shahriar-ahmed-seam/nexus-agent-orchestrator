"""Calculator tool — evaluates arithmetic expressions safely.

Uses an AST whitelist (no `eval`/`exec`). Supports +, -, *, /, //, %, **,
unary -, parentheses, ints, and floats. Anything else raises.
"""

from __future__ import annotations

import ast
import operator as op
from typing import Any

from .base import Tool, ToolResult

_BIN_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
}
_UNARY_OPS = {ast.UAdd: op.pos, ast.USub: op.neg}


def _evaluate(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise ValueError(f"unsupported constant: {node.value!r}")
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        return _BIN_OPS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_evaluate(node.operand))
    raise ValueError(f"unsupported expression: {ast.dump(node)}")


class CalculatorTool(Tool):
    name = "calculator"
    description = (
        "Evaluate a single-line arithmetic expression. "
        "Supports +, -, *, /, //, %, **, parentheses, integers and floats."
    )
    input_schema: dict[str, Any] = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Arithmetic expression, e.g. '2 * (3 + 4)'.",
            }
        },
        "required": ["expression"],
        "additionalProperties": False,
    }

    async def run(self, *, expression: str, **_: Any) -> ToolResult:
        try:
            tree = ast.parse(expression, mode="eval")
            value = _evaluate(tree)
        except (ValueError, SyntaxError, ZeroDivisionError) as exc:
            return ToolResult(ok=False, output=None, error=str(exc))
        return ToolResult(ok=True, output=value, meta={"expression": expression})
