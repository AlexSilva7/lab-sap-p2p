"""Aula 4.5: quantos registros há em cada API do fluxo, da requisição à contabilidade.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")

APIS = [
    ("Requisição", "API_PURCHASEREQ_PROCESS_SRV", "A_PurchaseRequisitionItem"),
    ("Pedido", "API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder"),
    ("Entrada", "API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentHeader"),
    ("Fatura", "API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice"),
    ("Contabilidade", "API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube"),
]

for etapa, servico, entidade in APIS:
    # $count devolve só o total, como texto puro, sem trazer os registros
    resposta = requests.get(f"{BASE}/{servico}/{entidade}/$count", auth=AUTH)
    resposta.raise_for_status()
    print(etapa.ljust(14), entidade.ljust(30), resposta.text.rjust(5))
