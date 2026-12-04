import unittest 
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx 
from fastapi.testclient import TestClient

from app import database
from app.main import app 

class PaymentTimeoutTest(unittest.TestCase):
    def test_timeout_preserva_pagamento_para_consulta(self):
        with TemporaryDirectory() as pasta:
            banco = Path(pasta) / "teste.sqlite3"

            with patch.object(database, "DB_PATH", banco):
                database.init_db()

                with TestClient(app) as client:
                    with patch("app.main.create_pix_charge") as gateway:
                        gateway.side_effect = httpx.ReadTimeout("Timeout simulado")
                        resposta = client.post("/payments", json={"amount_cents": 1590})

                    self.assertEqual(resposta.status_code, 504)
                    payment_id = resposta.json()["detail"]["id"]
                    gateway.assert_called_once_with(1590, payment_id)

                    consulta = client.get(f"/payments/{payment_id}")
                    self.assertEqual(consulta.status_code, 200)
                    self.assertEqual(consulta.json()["status"], "processing")
                    self.assertIsNone(consulta.json()["provider_id"])

    def test_recusa_do_gateway_marca_pagamento_como_failed(self):
        pedido = httpx.Request("POST", "https://gateway.test/payments")
        recusa = httpx.Response(400, request=pedido)
        erro = httpx.HTTPStatusError(
            "Cobrança inválida", request=pedido, response=recusa
        )

        with TemporaryDirectory() as pasta:
            banco = Path(pasta) / "teste.sqlite3"

            with patch.object(database, "DB_PATH", banco):
                database.init_db()

                with TestClient(app) as client:
                    with patch("app.main.create_pix_charge", side_effect=erro) as gateway:
                        resposta = client.post("/payments", json={"amount_cents": 1590})

                    self.assertEqual(resposta.status_code, 502)
                    payment_id = resposta.json()["detail"]["id"]
                    gateway.assert_called_once_with(1590, payment_id)

                    consulta = client.get(f"/payments/{payment_id}")
                    self.assertEqual(consulta.status_code, 200)
                    self.assertEqual(consulta.json()["status"], "failed")
                    self.assertIsNone(consulta.json()["provider_id"])