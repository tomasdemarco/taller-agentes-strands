from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)

# Tarjeta y monto que el emisor simulado siempre aprueba.
BASE = {"comercio_id": "C007", "terminal_id": "C007-T1", "marca": "visa", "producto": "credito",
        "bin": "451234", "monto": 1000.0, "moneda": "ARS", "cuotas": 1, "modo_ingreso": "chip"}


def autorizar(**cambios):
    return cliente.post("/autorizaciones", json={**BASE, **cambios}).json()


def test_salud():
    assert cliente.get("/salud").json()["estado"] == "ok"


def test_venta_en_un_pago_se_aprueba():
    assert autorizar()["codigo_respuesta"] == "00"


def test_venta_en_6_cuotas_se_aprueba():
    assert autorizar(cuotas=6)["codigo_respuesta"] == "00"


def test_venta_en_9_cuotas_se_aprueba():
    assert autorizar(cuotas=9)["codigo_respuesta"] == "00"


def test_cuotas_no_permitidas_se_rechazan():
    assert autorizar(cuotas=18)["codigo_respuesta"] == "12"


def test_debito_en_cuotas_se_rechaza():
    assert autorizar(producto="debito", cuotas=3)["codigo_respuesta"] == "12"


def test_moneda_no_soportada_se_rechaza():
    assert autorizar(moneda="EUR")["codigo_respuesta"] == "12"
