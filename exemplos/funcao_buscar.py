"""Aula 5.1: uma função para buscar dados em qualquer API do laboratório.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")


def buscar(servico, entidade, **opcoes):
    """Busca registros. As opções do OData vão sem o $: top=5 vira $top=5."""
    parametros = {"$format": "json"}
    for nome, valor in opcoes.items():
        parametros["$" + nome] = valor

    resposta = requests.get(f"{BASE}/{servico}/{entidade}", auth=AUTH, params=parametros, timeout=30)
    resposta.raise_for_status()          # se deu erro, para aqui e avisa
    return resposta.json()["d"]["results"]


pedidos = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", top=3)
for pedido in pedidos:
    print("Pedido", pedido["PurchaseOrder"], "| fornecedor", pedido["Supplier"])

faturas = buscar("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice", top=3)
for fatura in faturas:
    print("Fatura", fatura["SupplierInvoice"], "| valor", fatura["InvoiceGrossAmount"])
