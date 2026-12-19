"""Aula 1.3: a primeira chamada à API mock do S/4HANA."""
import requests

URL = "http://localhost:8000/sap/opu/odata/sap/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder"

resposta = requests.get(
    URL,
    auth=("aluno", "sap123"),
    params={"$top": 5, "$format": "json"},
)

print("Status:", resposta.status_code)

pedidos = resposta.json()["d"]["results"]
for pedido in pedidos:
    print(pedido["PurchaseOrder"], pedido["Supplier"], pedido["CompanyCode"])
