"""Aula 6.1: o que cada linha representa? Conta as linhas e confere a chave de cada tabela do fluxo.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from base_p2p import conectar

sap = conectar()

TABELAS = [
    ("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", ["PurchaseOrder"]),
    ("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrderItem", ["PurchaseOrder", "PurchaseOrderItem"]),
    ("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem", ["PurchaseOrder", "PurchaseOrderItem"]),
    ("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SuplrInvcItemPurOrdRef", ["PurchaseOrder", "PurchaseOrderItem"]),
    ("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice", ["SupplierInvoice", "FiscalYear"]),
]

for servico, entidade, chave in TABELAS:
    df = sap.tabela(servico, entidade, select=",".join(chave))
    repetidas = df.duplicated(chave).sum()          # linhas cuja chave já apareceu antes
    print(f"{entidade:26} {len(df):4} linhas | chave repetida: {repetidas}")
