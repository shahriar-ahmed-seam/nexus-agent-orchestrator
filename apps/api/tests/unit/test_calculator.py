"""Calculator tool — pure unit tests."""

from __future__ import annotations

import pytest

from nexus.tools.calculator import CalculatorTool


@pytest.mark.parametrize(
    "expr, expected",
    [
        ("2 + 3", 5.0),
        ("2 * (3 + 4)", 14.0),
        ("10 / 4", 2.5),
        ("10 // 3", 3.0),
        ("2 ** 8", 256.0),
        ("-3 + 5", 2.0),
        ("17 % 5", 2.0),
    ],
)
async def test_calculator_evaluates(expr: str, expected: float) -> None:
    tool = CalculatorTool()
    result = await tool.run(expression=expr)
    assert result.ok
    assert result.output == pytest.approx(expected)


async def test_calculator_rejects_unsafe_input() -> None:
    tool = CalculatorTool()
    result = await tool.run(expression="__import__('os').system('echo nope')")
    assert not result.ok
    assert result.error


async def test_calculator_handles_division_by_zero() -> None:
    tool = CalculatorTool()
    result = await tool.run(expression="1/0")
    assert not result.ok
