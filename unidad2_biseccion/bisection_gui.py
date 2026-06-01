from __future__ import annotations

import os
import tempfile

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableView,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)

from bisection import BisectionResult, IterRow, method_bisection
from export_utils import export_to_excel, export_to_pdf
from plot_utils import render_function_plot


class IterTableModel(QAbstractTableModel):
    headers = ["i", "a", "b", "xr", "f(xr)", "error"]

    def __init__(self, rows: list[IterRow] | None = None):
        super().__init__()
        self._rows = rows or []

    def rowCount(self, parent=QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        return len(self.headers)

    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        r = self._rows[index.row()]
        c = index.column()
        if c == 0:
            return str(r.i)
        if c == 1:
            return f"{r.a:.10g}"
        if c == 2:
            return f"{r.b:.10g}"
        if c == 3:
            return f"{r.xr:.10g}"
        if c == 4:
            return f"{r.fxr:.10g}"
        if c == 5:
            return f"{r.error:.10g}"
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return self.headers[section]
        return str(section + 1)

    def setRows(self, rows: list[IterRow]):
        self.beginResetModel()
        self._rows = rows
        self.endResetModel()


class BisectionWindow(QMainWindow):
    @staticmethod
    def create_app():
        return QApplication.instance() or QApplication([])

    def __init__(self):
        super().__init__()
        self.setWindowTitle("BISECCION")
        self.setMinimumSize(1100, 720)

        self._last_result: BisectionResult | None = None

        root = QWidget()
        self.setCentralWidget(root)

        root.setStyleSheet(
            """
            QWidget { background-color: #0b1220; color: #e5e7eb; }
            QFrame { background-color: #111c33; border-radius: 12px; }
            QLabel { color: #e5e7eb; }
            QLineEdit, QTextEdit {
                background-color: #0f172a; border: 1px solid #1f2a44; border-radius: 10px;
                padding: 10px; color: #e5e7eb;
            }
            QPushButton {
                background-color: #1f6feb; border: none; border-radius: 12px;
                padding: 10px 14px; font-weight: 600;
            }
            QPushButton:hover { background-color: #2563eb; }
            QPushButton:disabled { background-color: #334155; }
            QTableView {
                background-color: #0f172a;
                border: 1px solid #1f2a44;
                border-radius: 12px;
                gridline-color: #233152;
            }
            QHeaderView::section {
                background-color: #0f172a;
                color: #e5e7eb;
                padding: 8px;
                border: 1px solid #1f2a44;
                font-weight: 700;
            }
            """
        )

        main_layout = QVBoxLayout(root)

        title = QLabel("BISECCION")
        title_font = QFont("Segoe UI", 30, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        top_card = QFrame()
        top_layout = QHBoxLayout(top_card)

        # Inputs panel
        inputs = QVBoxLayout()
        inputs.addWidget(self._make_label("Función f(x)"))
        self.func_edit = QLineEdit()
        self.func_edit.setPlaceholderText("Ej: x^3-2   o   sin(x)" )
        self.func_edit.setText("x^3-2")
        inputs.addWidget(self.func_edit)

        grid = QVBoxLayout()
        row1 = QHBoxLayout()
        row1.addWidget(self._make_label("A"))
        self.a_edit = QLineEdit(); self.a_edit.setText("1")
        row1.addWidget(self.a_edit)

        row1.addWidget(self._make_label("B"))
        self.b_edit = QLineEdit(); self.b_edit.setText("2")
        row1.addWidget(self.b_edit)
        grid.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(self._make_label("Tolerancia"))
        self.tol_edit = QLineEdit(); self.tol_edit.setText("1e-6")
        row2.addWidget(self.tol_edit)

        row2.addWidget(self._make_label("Máximas Iteraciones"))
        self.max_iter_edit = QLineEdit(); self.max_iter_edit.setText("50")
        row2.addWidget(self.max_iter_edit)
        grid.addLayout(row2)

        inputs.addLayout(grid)

        # Buttons
        btn_row = QHBoxLayout()
        self.calc_btn = QPushButton("Calcular")
        self.close_btn = QPushButton("Cerrar")
        self.calc_btn.clicked.connect(self.on_calcular)
        self.close_btn.clicked.connect(self.close)
        btn_row.addWidget(self.calc_btn)
        btn_row.addWidget(self.close_btn)
        inputs.addLayout(btn_row)

        top_layout.addLayout(inputs, 2)

        # Output summary panel
        out_panel = QVBoxLayout()
        out_panel.addWidget(self._make_label("Resultados"))
        self.summary = QTextEdit()
        self.summary.setReadOnly(True)
        self.summary.setFixedHeight(120)
        out_panel.addWidget(self.summary)

        # Export buttons
        exp_row = QHBoxLayout()
        self.export_pdf_btn = QPushButton("Exportar a PDF")
        self.export_excel_btn = QPushButton("Exportar a Excel")
        self.export_pdf_btn.setEnabled(False)
        self.export_excel_btn.setEnabled(False)
        self.export_pdf_btn.clicked.connect(self.on_export_pdf)
        self.export_excel_btn.clicked.connect(self.on_export_excel)
        exp_row.addWidget(self.export_excel_btn)
        exp_row.addWidget(self.export_pdf_btn)
        out_panel.addLayout(exp_row)

        # Plot placeholder (we render to file and show in message)
        self.plot_btn = QPushButton("Ver gráfica")
        self.plot_btn.setEnabled(False)
        self.plot_btn.clicked.connect(self.on_plot)
        out_panel.addWidget(self.plot_btn)

        top_layout.addLayout(out_panel, 1)
        main_layout.addWidget(top_card)

        # Table
        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)
        self.table = QTableView()
        self.model = IterTableModel([])
        self.table.setModel(self.model)
        self.table.setSortingEnabled(False)
        table_layout.addWidget(self.table)
        main_layout.addWidget(table_card, 1)

        # Column resizing
        self.table.horizontalHeader().setStretchLastSection(True)

    def _make_label(self, text: str) -> QLabel:
        lab = QLabel(text)
        lab.setFont(QFont("Segoe UI", 11, QFont.Bold))
        return lab

    def _get_inputs(self):
        func = self.func_edit.text().strip()
        if not func:
            raise ValueError("Ingrese la función")

        def to_float(s: str, name: str) -> float:
            try:
                return float(s.replace(",", "."))
            except Exception:
                raise ValueError(f"{name} debe ser numérico")

        def to_int(s: str, name: str) -> int:
            try:
                # admite "50" o "50.0"
                return int(float(s.replace(",", ".")))
            except Exception:
                raise ValueError(f"{name} debe ser entero")

        a = to_float(self.a_edit.text().strip(), "A")
        b = to_float(self.b_edit.text().strip(), "B")
        tol = to_float(self.tol_edit.text().strip(), "Tolerancia")
        max_iter = to_int(self.max_iter_edit.text().strip(), "Máximas Iteraciones")
        return func, a, b, tol, max_iter

    def on_calcular(self):
        try:
            func, a, b, tol, max_iter = self._get_inputs()

            self.calc_btn.setEnabled(False)
            self.summary.setText("Calculando...")

            res = method_bisection(func, a, b, tol, max_iter)
            self._last_result = res

            self.model.setRows(res.rows)

            self.summary.setText(
                "".join([
                    f"Iteración de paro: {res.iter_paro}\n",
                    f"Xi (xr): {res.xi}\n",
                    f"Error final: {res.error_final}\n",
                    f"Motivo de paro: {res.motivo_paro}\n",
                ])
            )

            self.export_pdf_btn.setEnabled(True)
            self.export_excel_btn.setEnabled(True)
            self.plot_btn.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.summary.setText("Error: " + str(e))
            self.model.setRows([])
            self._last_result = None
            self.export_pdf_btn.setEnabled(False)
            self.export_excel_btn.setEnabled(False)
            self.plot_btn.setEnabled(False)
        finally:
            self.calc_btn.setEnabled(True)

    def on_export_excel(self):
        if not self._last_result:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Excel", "biseccion.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        try:
            export_to_excel(self._last_result.rows, path)
            QMessageBox.information(self, "OK", f"Excel exportado en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo exportar a Excel:\n{e}")

    def on_export_pdf(self):
        if not self._last_result:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", "biseccion.pdf", "PDF (*.pdf)")
        if not path:
            return
        try:
            export_to_pdf(
                self._last_result.rows,
                path,
                self._last_result.iter_paro,
                self._last_result.xi,
                self._last_result.error_final,
                self._last_result.motivo_paro,
            )
            QMessageBox.information(self, "OK", f"PDF exportado en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo exportar a PDF:\n{e}")

    def on_plot(self):
        if not self._last_result:
            return
        try:
            func = self.func_edit.text().strip()
            a = float(self.a_edit.text().strip().replace(",", "."))
            b = float(self.b_edit.text().strip().replace(",", "."))

            tmp_dir = tempfile.gettempdir()
            out_img = os.path.join(tmp_dir, "biseccion_plot.png")
            render_function_plot(func, a, b, out_img, xi=self._last_result.xi)

            QMessageBox.information(
                self,
                "Gráfica generada",
                f"La gráfica se guardó en:\n{out_img}",
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo generar la gráfica:\n{e}")

