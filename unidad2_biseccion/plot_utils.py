from __future__ import annotations

from typing import Optional, Tuple

import numpy as np
import matplotlib

# Si se ejecuta sin backend interactivo, forzamos uno compatible
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sympy as sp


def normalize_expression(expr: str) -> str:
    return expr.strip().replace("^", "**")


def build_sym_expr(expr: str) -> sp.Expr:
    x = sp.Symbol("x")
    expr_norm = normalize_expression(expr)
    return sp.sympify(expr_norm, locals={"sin": sp.sin, "cos": sp.cos, "x": x})


def render_function_plot(
    func_expr: str,
    a: float,
    b: float,
    out_path: str,
    xi: Optional[float] = None,
) -> Tuple[str, float, float]:
    sym_expr = build_sym_expr(func_expr)
    x = sp.Symbol("x")

    f_lamb = sp.lambdify(x, sym_expr, modules=["numpy", "math"])

    left, right = (a, b) if a < b else (b, a)
    margin = 0.1 * (right - left) if right != left else 1.0
    xs = np.linspace(left - margin, right + margin, 600)

    try:
        ys = f_lamb(xs)
        ys = np.array(ys, dtype=float)
    except Exception:
        # Si hay problemas numéricos, omitimos la gráfica
        ys = None

    plt.figure(figsize=(7, 4.2), dpi=120)
    plt.title("Gráfica de la función")
    plt.grid(True, alpha=0.3)

    if ys is not None and np.all(np.isfinite(ys)):
        plt.plot(xs, ys, color="#1f6feb", linewidth=2)
        plt.axhline(0, color="#6b7280", linewidth=1)
    else:
        plt.text(0.1, 0.5, "No se pudo graficar (valores no numéricos).", fontsize=11)

    if xi is not None:
        plt.axvline(xi, color="#ef4444", linestyle="--", linewidth=1.8, label=f"Xi={xi:.6g}")
        plt.legend(loc="best")

    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

    return out_path, left, right

