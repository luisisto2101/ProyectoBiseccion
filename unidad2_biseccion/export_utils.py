from __future__ import annotations

from typing import List

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from bisection import IterRow


def export_to_excel(rows: List[IterRow], out_path: str) -> None:
    data = [{
        "i": r.i,
        "a": r.a,
        "b": r.b,
        "xr": r.xr,
        "f(xr)": r.fxr,
        "error": r.error,
    } for r in rows]

    df = pd.DataFrame(data)
    df.to_excel(out_path, index=False)


def export_to_pdf(
    rows: List[IterRow],
    out_path: str,
    iter_paro: int | None,
    xi: float | None,
    error_final: float | None,
    motivo_paro: str,
) -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(out_path, pagesize=A4)

    story = []
    story.append(Paragraph("Método de Bisección", styles["Title"]))
    story.append(Spacer(1, 10))

    story.append(Paragraph(f"Iteración de paro: {iter_paro}", styles["BodyText"]))
    story.append(Paragraph(f"Xi (xr): {xi}", styles["BodyText"]))
    story.append(Paragraph(f"Error final: {error_final}", styles["BodyText"]))
    story.append(Paragraph(f"Motivo de paro: {motivo_paro}", styles["BodyText"]))
    story.append(Spacer(1, 12))

    headers = ["i", "a", "b", "xr", "f(xr)", "error"]
    table_data = [headers]
    for r in rows:
        table_data.append([
            r.i,
            f"{r.a:.10g}",
            f"{r.b:.10g}",
            f"{r.xr:.10g}",
            f"{r.fxr:.10g}",
            f"{r.error:.10g}",
        ])

    tbl = Table(table_data, hAlign="LEFT")
    tbl_style = TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94a3b8")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]
    )
    tbl.setStyle(tbl_style)

    story.append(tbl)
    doc.build(story)

