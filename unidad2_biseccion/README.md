# Bisección (Python GUI)

Proyecto GUI estilo calculadora para implementar el **Método de Bisección** con exportación a **Excel** y **PDF** y gráfica.

## Requisitos
- Python 3.10+ recomendado

## Instalación de dependencias
```bash
pip install PySide6 sympy pandas openpyxl reportlab matplotlib
```

## Ejecutar
```bash
python main.py
```

## Función
Se acepta sintaxis tipo:
- `x^3-2` (también `x**3-2`)
- `sin(x)`, `cos(x)`

## Validaciones
- `f(a) * f(b) < 0`
- Entradas numéricas válidas
- Manejo de errores de parseo/evaluación

