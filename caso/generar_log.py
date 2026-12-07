"""Genera caso/autorizaciones_noviembre.jsonl: el log de producción (ficticio) de la API de autorizaciones.

Simula cada venta con la versión de la API que estaba desplegada en ese momento:
- hasta el 17/11 05:10, la 1.4.0 (cuotas 1, 3, 6 o 12; timeout 3000 ms);
- desde el 17/11 05:10, la 1.4.2 (cuotas de 1 al máximo; timeout 2000 ms), con el bug de la regla de cuotas.

La consulta al emisor usa el mismo simulador que la API (api-autorizaciones/app/emisor.py).

Uso: python caso/generar_log.py   (la semilla es fija: siempre sale el mismo archivo)
"""
import json
import pathlib
import random
import sys
from datetime import datetime, timedelta

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "api-autorizaciones"))
from app import emisor  # noqa: E402

random.seed(2041)
SALIDA = AQUI / "autorizaciones_noviembre.jsonl"
DESPLIEGUE = datetime(2026, 11, 17, 5, 10)

# (id, nombre, rubro, terminales, peso de ventas, probabilidad de vender en cuotas)
COMERCIOS = [
    ("C001", "Supermercado La Esquina", "supermercado", 3, 2.0, 0.15),
    ("C002", "Farmacia Central", "farmacia", 2, 1.0, 0.10),
    ("C003", "Estación Ruta 8", "combustible", 3, 2.0, 0.05),
    ("C004", "Librería El Faro", "libreria", 1, 0.6, 0.30),
    ("C005", "Tienda Online Mundo", "ecommerce", 1, 1.2, 0.50),
    ("C006", "Café del Puerto", "gastronomia", 2, 1.0, 0.05),
    ("C007", "Electro Hogar", "electrodomesticos", 2, 1.5, 0.85),
    ("C008", "Ropa Andina", "indumentaria", 2, 1.0, 0.60),
    ("C009", "Viajes Sur", "turismo", 1, 0.7, 0.80),
    ("C010", "Kiosco 24", "kiosco", 1, 1.0, 0.02),
]
BINES = {"visa": ["451234", "454545", "450799", "476173"], "mastercard": ["530011", "520000", "545454"],
         "amex": ["371234", "341111"]}


def elegir(opciones):
    valores, pesos = zip(*opciones, strict=True)
    return random.choices(valores, weights=pesos)[0]


def version(fecha):
    return "1.4.2" if fecha >= DESPLIEGUE else "1.4.0"


def validar(fecha, producto, cuotas):
    """Las reglas de cuotas de cada versión, tal como están en el código."""
    if producto == "debito" and cuotas != 1:
        return "12"
    if version(fecha) == "1.4.0":
        return None if cuotas in (1, 3, 6, 12) else "12"
    return None if 1 <= cuotas < 12 else "12"  # 1.4.2: el bug de la regla R4


def main():
    filas = []
    inicio = datetime(2026, 11, 1)
    for i in range(1, 1801):
        cid, nombre, rubro, terminales, _, p_cuotas = random.choices(COMERCIOS, weights=[c[4] for c in COMERCIOS])[0]
        fecha = inicio + timedelta(minutes=random.randint(7 * 60, 30 * 24 * 60 - 60))
        if not 7 <= fecha.hour <= 22:  # casi no hay ventas de madrugada
            fecha = fecha.replace(hour=random.randint(8, 21))
        marca = elegir([("visa", 0.5), ("mastercard", 0.4), ("amex", 0.1)])
        producto = "credito" if marca == "amex" or random.random() < 0.6 else "debito"
        cuotas = 1
        if producto == "credito" and random.random() < p_cuotas:
            opciones = [(3, 0.3), (6, 0.3), (12, 0.4)]
            if fecha >= DESPLIEGUE and cid in ("C007", "C008", "C009"):
                opciones.append((9, 0.25))  # la promo nueva en 9 cuotas que habilitó la 1.4.2
            cuotas = elegir(opciones)
        modo = "ecommerce" if rubro == "ecommerce" else elegir(
            [("chip", 0.4), ("contactless", 0.4), ("qr", 0.15), ("manual", 0.05)])
        bin_tarjeta = random.choice(BINES[marca])
        monto = round(random.lognormvariate(10.2 if cuotas > 1 else 9.3, 0.8), 2)
        timeout = 2000 if fecha >= DESPLIEGUE else 3000
        codigo = validar(fecha, producto, cuotas) or emisor.consultar(bin_tarjeta, monto, timeout)
        demora = 15 if codigo == "12" else min(emisor.demora_ms(bin_tarjeta, monto), timeout) + 40
        filas.append({
            "id": f"A{i:05d}", "fecha": fecha.strftime("%Y-%m-%d %H:%M:%S"), "version_api": version(fecha),
            "comercio_id": cid, "comercio": nombre, "rubro": rubro,
            "terminal_id": f"{cid}-T{random.randint(1, terminales)}", "marca": marca, "producto": producto,
            "bin": bin_tarjeta, "monto": monto, "moneda": "ARS", "cuotas": cuotas, "modo_ingreso": modo,
            "codigo_respuesta": codigo, "duracion_ms": demora,
        })
    filas.sort(key=lambda f: f["fecha"])
    with SALIDA.open("w", encoding="utf-8", newline="\n") as f:
        for fila in filas:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print(f"{len(filas)} autorizaciones en {SALIDA}")


if __name__ == "__main__":
    main()
