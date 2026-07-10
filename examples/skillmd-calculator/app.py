"""Smallest-possible SkillMD service: a safe arithmetic calculator.

Two endpoints:
  GET  /health     -- liveness check
  POST /calculate  -- evaluate a numeric expression, e.g. {"expression": "2 + 2 * 3"}

The expression is parsed with `ast` and only numeric literals plus
+ - * / ** and parentheses are allowed -- there is no `eval()` on
untrusted input.
"""

from __future__ import annotations

import ast
import operator

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="skillmd-calculator")

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError(f"unsupported expression: {ast.dump(node)}")


def safe_eval(expression: str) -> float:
    try:
        tree = ast.parse(expression, mode="eval")
        return _eval(tree.body)
    except (SyntaxError, ValueError, ZeroDivisionError, TypeError) as exc:
        raise ValueError(str(exc)) from exc


class CalculateRequest(BaseModel):
    expression: str


class CalculateResponse(BaseModel):
    expression: str
    result: float


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/calculate", response_model=CalculateResponse)
def calculate(req: CalculateRequest) -> CalculateResponse:
    try:
        result = safe_eval(req.expression)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CalculateResponse(expression=req.expression, result=result)
