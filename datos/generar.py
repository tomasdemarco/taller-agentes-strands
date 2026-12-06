"""Genera datos/transacciones.csv: transacciones ficticias de un adquirente para el taller (no son datos reales).

Uso: python datos/generar.py   (la semilla es fija: siempre sale el mismo archivo)
"""
import csv
import pathlib
import random
from datetime import datetime, timedelta

random.seed(42)
SALIDA = pathlib.Path(__file__).with_name("transacciones.csv")

# (id, nombre, rubro, terminales, peso): el peso es cuánto vende cada comercio en relación a los demás.
COMERCIOS = [
    ("C001", "Supermercado La Esquina", "supermercado", 3, 2.0), ("C002", "Farmacia Central", "farmacia", 2, 1.0),
    ("C003", "Estación Ruta 8", "combustible", 3, 3.0), ("C004", "Librería El Faro", "libreria", 1, 0.6),
    ("C005", "Tienda Online Mundo", "ecommerce", 1, 1.2), ("C006", "Café del Puerto", "gastronomia", 2, 1.0),
    ("C007", "Electro Hogar", "electrodomesticos", 2, 0.8), ("C008", "Ropa Andina", "indumentaria", 2, 0.8),
    ("C009", "Viajes Sur", "turismo", 1, 0.6), ("C010", "Kiosco 24", "kiosco", 1, 1.0),
]
MARCAS = [("visa", 0.5), ("mastercard", 0.4), ("amex", 0.1)]
MODOS = [("chip", 0.4), ("contactless", 0.4), ("qr", 0.15), ("manual", 0.05)]
CODIGOS = [("00", 0.86), ("05", 0.04), ("51", 0.05), ("54", 0.015), ("91", 0.02), ("14", 0.015)]
# El problema "escondido" que tienen que encontrar los agentes: desde una actualización de software el 15/11,
# la terminal 2 de la estación de servicio rechaza las contactless con 58 (transacción no permitida a la terminal).
TERMINAL_FALLA, DESDE_FALLA = "C003-T2", datetime(2026, 11, 15, 6, 0)


def elegir(opciones):
    r, acum = random.random(), 0.0
    for valor, peso in opciones:
        acum += peso
        if r <= acum:
            return valor
    return opciones[-1][0]


def main():
    inicio = datetime(2026, 11, 1)
    filas = []
    for i in range(1, 601):
        cod, nombre, rubro, terminales, _ = random.choices(COMERCIOS, weights=[c[4] for c in COMERCIOS])[0]
        terminal = f"{cod}-T{random.randint(1, terminales)}"
        modo = "ecommerce" if rubro == "ecommerce" else elegir(MODOS)
        if rubro == "combustible" and random.random() < 0.4:  # en la estación casi todos pagan acercando la tarjeta
            modo = "contactless"
        marca = elegir(MARCAS)
        producto = "credito" if marca == "amex" else random.choice(["credito", "debito"])
        codigo = elegir(CODIGOS)
        fecha = inicio + timedelta(minutes=random.randint(0, 30 * 24 * 60))
        if terminal == TERMINAL_FALLA and modo == "contactless" and fecha >= DESDE_FALLA and random.random() < 0.9:
            codigo = "58"
        monto = round(random.lognormvariate(9.5, 0.9), 2)
        cuotas = random.choice([1, 1, 1, 3, 6, 12]) if producto == "credito" else 1
        filas.append({
            "id": f"T{i:04d}", "fecha": fecha.strftime("%Y-%m-%d %H:%M"),
            "comercio_id": cod, "comercio": nombre, "rubro": rubro, "terminal": terminal,
            "marca": marca, "producto": producto, "modo_ingreso": modo, "monto": monto, "moneda": "ARS",
            "cuotas": cuotas, "codigo_respuesta": codigo, "aprobada": "si" if codigo == "00" else "no",
        })
    filas.sort(key=lambda f: f["fecha"])
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} transacciones en {SALIDA}")


if __name__ == "__main__":
    main()
