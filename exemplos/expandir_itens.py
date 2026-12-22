"""Aula 5.4: $expand, para trazer o cabeçalho e os itens numa chamada só.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")

resposta = requests.get(
    f"{BASE}/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder",
    auth=AUTH,
    timeout=30,
    params={
        "$filter": "Supplier eq '100045'",
        "$expand": "to_PurchaseOrderItem",
        "$format": "json",
    },
)
resposta.raise_for_status()
pedidos = resposta.json()["d"]["results"]

# Cada pedido traz a lista de itens dentro dele. Queremos uma linha por item.
linhas = []
for pedido in pedidos:
    for item in pedido["to_PurchaseOrderItem"]["results"]:
        linhas.append({
            "Pedido": pedido["PurchaseOrder"],         # do cabeçalho
            "Fornecedor": pedido["Supplier"],          # do cabeçalho
            "Item": item["PurchaseOrderItem"],         # do item
            "Material": item["Material"],              # do item
            "Quantidade": float(item["OrderQuantity"]),
        })

df = pd.DataFrame(linhas)
print("Pedidos:", len(pedidos), "| itens:", len(df))
print(df.head())
