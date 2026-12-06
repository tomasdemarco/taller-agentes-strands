"""Genera datos/transacciones.csv: transacciones de pago ficticias para el taller (no son datos reales).

Uso: python datos/generar.py   (la semilla es fija: siempre sale el mismo archivo)
"""
import csv
import pathlib
import random
from datetime import datetime, timedelta

random.seed(42)
SALIDA = pathlib.Path(__file__).with_name("transacciones.csv")

COMERCIOS = [
    ("C001", "Supermercado La Esquina", "supermercado"), ("C002", "Farmacia Central", "farmacia"),
    ("C003", "Estación Ruta 8", "combustible"), ("C004", "Librería El Faro", "libreria"),
    ("C005", "Tienda Online Mundo", "ecommerce"), ("C006", "Café del Puerto", "gastronomia"),
    ("C007", "Electro Hogar", "electrodomesticos"), ("C008", "Ropa Andina", "indumentaria"),
    ("C009", "Viajes Sur", "turismo"), ("C010", "Kiosco 24", "kiosco"),
]
MARCAS = [("visa", 0.45), ("mastercard", 0.35), ("amex", 0.1), ("cabal", 0.1)]
MODOS = [("chip", 0.35), ("contactless", 0.3), ("ecommerce", 0.2), ("qr", 0.1), ("manual", 0.05)]
CODIGOS = [("00", 0.82), ("05", 0.05), ("51", 0.06), ("54", 0.02), ("91", 0.03), ("14", 0.02)]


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
    for i in range(1, 501):
        cod, nombre, rubro = random.choice(COMERCIOS)
        modo = "ecommerce" if rubro == "ecommerce" else elegir(MODOS)
        marca = elegir(MARCAS)
        producto = "credito" if marca == "amex" else random.choice(["credito", "debito"])
        codigo = elegir(CODIGOS)
        # Un problema "escondido" para que lo encuentren los agentes: el emisor no responde (91) en las de Cabal por QR.
        if marca == "cabal" and rubro != "ecommerce" and random.random() < 0.4:
            modo = "qr"
        if marca == "cabal" and modo == "qr" and random.random() < 0.7:
            codigo = "91"
        monto = round(random.lognormvariate(9, 1), 2)
        cuotas = random.choice([1, 1, 1, 3, 6, 12]) if producto == "credito" else 1
        filas.append({
            "id": f"T{i:04d}",
            "fecha": (inicio + timedelta(minutes=random.randint(0, 30 * 24 * 60))).strftime("%Y-%m-%d %H:%M"),
            "comercio_id": cod, "comercio": nombre, "rubro": rubro, "marca": marca, "producto": producto,
            "modo_ingreso": modo, "monto": monto, "moneda": "ARS", "cuotas": cuotas, "codigo_respuesta": codigo,
            "aprobada": "si" if codigo == "00" else "no",
        })
    filas.sort(key=lambda f: f["fecha"])
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} transacciones en {SALIDA}")


if __name__ == "__main__":
    main()
