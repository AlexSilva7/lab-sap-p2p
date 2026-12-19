"""Teste rápido da mock: python testar.py (com a mock no ar)."""
import requests

B = "http://localhost:8000/sap/opu/odata/sap"
A = ("aluno", "sap123")
assert requests.get(f"{B}/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder").status_code == 401
r = requests.get(f"{B}/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder('4500001234')",
                 auth=A, params={"$expand": "to_PurchaseOrderItem"}).json()["d"]
assert r["Supplier"] == "100045" and r["to_PurchaseOrderItem"]["results"][0]["NetPriceAmount"] == "12.50"
n = int(requests.get(f"{B}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice/$count", auth=A).text)
d = requests.get(f"{B}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice", auth=A,
                 params={"$inlinecount": "allpages", "$top": 10}).json()["d"]
assert int(d["__count"]) == n and len(d["results"]) == 10 and "__next" not in d
e = requests.get(f"{B}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice", auth=A, params={"$filter": "x eq 1"})
assert e.status_code == 400
print("ok:", n, "faturas")
