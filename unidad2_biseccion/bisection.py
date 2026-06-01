from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Tuple

import sympy as sp


@dataclass
class IterRow:
    i: int
    a: float
    b: float
    xr: float
    fxr: float
    error: float


@dataclass
class BisectionResult:
    rows: List[IterRow]
    xi: float | None
    error_final: float | None
    iter_paro: int | None
    motivo_paro: str


def _normalize_expression(expr: str) -> str:
    # Permite ^ como potencia
    expr = expr.strip()
    expr = expr.replace("^", "**")
    return expr


def build_function(expr: str) -> Tuple[Callable[[float], float], sp.Expr]:
    """Convierte una expresión tipo texto en una función numérica f(x)."""
    x = sp.Symbol("x")
    expr_norm = _normalize_expression(expr)
    try:
        sym_expr = sp.sympify(expr_norm, locals={"sin": sp.sin, "cos": sp.cos, "x": x})
    except Exception as e:
        raise ValueError(f"No se pudo interpretar la función: {e}")

    f_lamb = sp.lambdify(x, sym_expr, modules=["math"])

    def f(val: float) -> float:
        try:
            out = f_lamb(val)
            return float(out)
        except Exception as e:
            raise ValueError(f"Error al evaluar la función en x={val}: {e}")

    return f, sym_expr


def method_bisection(
    func_expr: str,
    a: float,
    b: float,
    tol: float,
    max_iter: int,
) -> BisectionResult:
    if tol <= 0:
        raise ValueError("La tolerancia debe ser > 0")
    if max_iter <= 0:
        raise ValueError("Las máximas iteraciones deben ser > 0")

    f, _sym_expr = build_function(func_expr)

    fa = f(a)
    fb = f(b)
    if fa * fb >= 0:
        raise ValueError("Debe cumplirse f(a) * f(b) < 0 para aplicar bisección")

    rows: List[IterRow] = []

    prev_xr = None
    motivo = "Máximo de iteraciones alcanzado"
    xi = None
    err_final = None
    iter_paro = None

    for i in range(1, max_iter + 1):
        xr = (a + b) / 2.0
        fxr = f(xr)

        if prev_xr is None:
            error = abs(b - a) / 2.0
        else:
            error = abs(xr - prev_xr)

        rows.append(IterRow(i=i, a=a, b=b, xr=xr, fxr=fxr, error=error))

        # Condiciones de paro
        if abs(fxr) == 0:
            motivo = "f(xr) = 0"
            xi = xr
            err_final = error
            iter_paro = i
            break

        if error <= tol:
            motivo = "Error <= tolerancia"
            xi = xr
            err_final = error
            iter_paro = i
            break

        # Actualizar intervalo
        if fa * fxr < 0:
            b = xr
            fb = fxr
        else:
            a = xr
            fa = fxr

        prev_xr = xr

        # Si llegamos al final sin break
        if i == max_iter:
            xi = xr
            err_final = error
            iter_paro = i

    return BisectionResult(
        rows=rows,
        xi=xi,
        error_final=err_final,
        iter_paro=iter_paro,
        motivo_paro=motivo,
    )

