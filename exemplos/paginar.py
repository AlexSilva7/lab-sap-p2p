"""Aula 5.5: baixar tudo, página por página, seguindo o __next.

Suba a API mock com páginas pequenas, para ver a paginação acontecer:
    python -m mock_s4 --pagina 200
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")


def buscar_tudo(servico, entidade, **opcoes):
    """Busca todos os registros, mesmo quando o SAP divide a resposta em páginas."""
    parametros = {"$format": "json"}
    for nome, valor in opcoes.items():
        parametros["$" + nome] = valor

    url = f"{BASE}/{servico}/{entidade}"
    registros = []
    while url:
        resposta = requests.get(url, auth=AUTH, params=parametros, timeout=30)
        resposta.raise_for_status()
        d = resposta.json()["d"]
        registros.extend(d["results"])       # junta esta página com as anteriores
        print("  página com", len(d["results"]), "| total até aqui:", len(registros))

        url = d.get("__next")                # o link da próxima página, ou None na última
        parametros = None                    # o link já traz os parâmetros
    return registros


partidas = buscar_tudo("API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube")

# Conferência: o total baixado tem que bater com o $count
total = requests.get(
    f"{BASE}/API_OPLACCTGDOCITEMCUBE_SRV/A_OperationalAcctgDocItemCube/$count", auth=AUTH, timeout=30
)
total.raise_for_status()
print("Baixados:", len(partidas), "| $count:", total.text)
