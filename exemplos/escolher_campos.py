"""Aula 5.3: $select, $orderby e $top: só as colunas necessárias, na ordem certa.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")
URL = f"{BASE}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice"

# 1. O tamanho da resposta, com todas as colunas e com quatro
completa = requests.get(URL, auth=AUTH, params={"$format": "json"}, timeout=30)
enxuta = requests.get(URL, auth=AUTH, timeout=30, params={
    "$select": "SupplierInvoice,FiscalYear,InvoicingParty,InvoiceGrossAmount",
    "$format": "json",
})
print("Todas as colunas:", round(len(completa.content) / 1024), "KB")
print("Quatro colunas:  ", round(len(enxuta.content) / 1024), "KB")

# 2. As 5 maiores faturas: ordena do maior para o menor e pega as primeiras
maiores = requests.get(URL, auth=AUTH, timeout=30, params={
    "$select": "SupplierInvoice,InvoicingParty,InvoiceGrossAmount",
    "$orderby": "InvoiceGrossAmount desc",
    "$top": 5,
    "$format": "json",
})
maiores.raise_for_status()
for fatura in maiores.json()["d"]["results"]:
    print(fatura["SupplierInvoice"], fatura["InvoicingParty"], fatura["InvoiceGrossAmount"].rjust(10))
