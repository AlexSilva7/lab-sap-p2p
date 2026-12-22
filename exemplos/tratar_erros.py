"""Aula 5.7: ler a mensagem de erro do SAP, tentar de novo e baixar mês a mês.

Suba a API mock com falhas de propósito, para ver as novas tentativas:
    python -m mock_s4 --falhas
"""
import time

import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")
URL = f"{BASE}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice"

TEMPORARIOS = {429, 500, 502, 503, 504}      # erros que podem passar sozinhos


def chamar(url, parametros, tentativas=4):
    """Faz a chamada. Se o erro for passageiro, espera e tenta de novo."""
    for tentativa in range(1, tentativas + 1):
        try:
            resposta = requests.get(url, auth=AUTH, params=parametros, timeout=30)
        except (requests.ConnectionError, requests.Timeout):
            motivo = "sem resposta"
        else:
            if resposta.ok:
                return resposta
            if resposta.status_code not in TEMPORARIOS:
                raise RuntimeError(f"Erro {resposta.status_code}: {mensagem(resposta)}")
            motivo = f"erro {resposta.status_code}"

        if tentativa < tentativas:
            espera = 2 ** (tentativa - 1)        # 1, 2, 4 segundos
            print(f"  {motivo}, nova tentativa em {espera} s")
            time.sleep(espera)
    raise RuntimeError(f"Desisti depois de {tentativas} tentativas: {motivo}")


def mensagem(resposta):
    """O SAP explica o erro dentro do JSON. Se não vier JSON, mostra o começo do texto."""
    try:
        return resposta.json()["error"]["message"]["value"]
    except (ValueError, KeyError, TypeError):
        return resposta.text[:200]


# 1. Um erro nosso: o campo não existe. Não adianta tentar de novo.
try:
    chamar(URL, {"$filter": "Fornecedor eq '100045'", "$format": "json"})
except RuntimeError as erro:
    print(erro)

# 2. Volume: um mês por vez, em vez do ano inteiro numa chamada só
faturas = []
for mes in range(1, 12):
    filtro = (f"PostingDate ge datetime'2026-{mes:02d}-01T00:00:00'"
              f" and PostingDate lt datetime'2026-{mes + 1:02d}-01T00:00:00'")
    resposta = chamar(URL, {"$filter": filtro, "$format": "json"})
    do_mes = resposta.json()["d"]["results"]
    faturas.extend(do_mes)
    print(f"Mês {mes:02d}: {len(do_mes)} faturas")

print("Total:", len(faturas))
