"""Aula 6.6: estorno, devolução, imposto retido e adiantamento. Compara a soma direta com a base.

Precisa da API mock no ar com os casos: python -m mock_s4 --casos
"""
from base_p2p import conectar, montar_base

sap = conectar()
base, faturas = montar_base(sap)
casos = base[base["PurchaseOrder"].str.startswith("45000020")].set_index("PurchaseOrder")
if casos.empty:
    raise SystemExit("Suba a mock com os casos: python -m mock_s4 --casos")

# A soma direta: tudo que aparece, sem olhar movimento nem estorno
filtro = "PurchaseOrder ge '4500002001'"
entradas = sap.tabela("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem", filter=filtro,
                      numeros=["QuantityInEntryUnit"])
itens = sap.tabela("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SuplrInvcItemPurOrdRef", filter=filtro,
                   numeros=["SupplierInvoiceItemAmount"])
casos["EntradaDireta"] = entradas.groupby("PurchaseOrder")["QuantityInEntryUnit"].sum()
casos["FaturaDireta"] = itens.groupby("PurchaseOrder")["SupplierInvoiceItemAmount"].sum()

print(casos[["EntradaDireta", "QtdRecebida", "FaturaDireta", "ValorFaturado"]].to_string())
print(casos[["ValorFaturado", "ValorPago", "ValorAcerto", "ValorRetido", "ValorAberto"]].to_string())
