# Finanzas personales (desktop Linux)

Aplicación de escritorio sencilla en Python para registrar ingresos y gastos, consultar balances mensuales y mostrar una alerta cuando el saldo del mes sea igual o menor al 10% de los ingresos.

## Requisitos
- Python 3.10 o superior
- Tkinter (en Debian/Ubuntu/Mint: `sudo apt install python3-tk`)
- pytest para ejecutar tests (`pip install pytest`)

## Ejecutar
Desde la carpeta raíz del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m finanzas.main
```

La base de datos SQLite se crea automáticamente en `~/.personal_finance/transactions.sqlite3`.

## Pruebas
```bash
pytest -v
```

## Regla del balance y alerta
- Balance mensual = ingresos del mes - gastos del mes.
- Porcentaje restante = balance / ingresos * 100, cuando los ingresos son mayores que cero.
- La alerta se activa si existen ingresos y balance <= 10% de ingresos. Un saldo negativo también activa la alerta.
- El umbral está parametrizado en `FinanceService` y se establece en 10% en `main.py`.

## Estructura
```text
src/finanzas/
  domain/                 Modelos y contrato del repositorio
  application/            Casos de uso y cálculo de resumen
  infrastructure/         Persistencia SQLite
  presentation/           Interfaz Tkinter
  main.py                Composición y punto de entrada
 tests/                  Pruebas unitarias del servicio
```

## Notas
- Los montos se manejan con `Decimal` para evitar errores típicos de precisión de punto flotante.
- Esta primera versión registra movimientos y permite eliminarlos; no incluye edición, exportación, presupuesto por categoría ni sincronización en nube.
- La aplicación guarda los datos localmente; considera realizar copias de respaldo del archivo SQLite.
