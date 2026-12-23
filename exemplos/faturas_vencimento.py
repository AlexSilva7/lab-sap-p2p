"""Aula 6.4: ligar cada fatura à contabilidade, para saber o vencimento e o pagamento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from base_p2p import conectar

sap = conectar()
faturas = sap.tabela(
    "API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice",
    select="SupplierInvoice,FiscalYear,InvoiceGrossAmount", numeros=["InvoiceGrossAmount"],
)
partidas = sap.tabela(
    "API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube",
    filter="OriginalReferenceDocument ne ''",             # só as partidas que nasceram de uma fatura
    select="OriginalReferenceDocument,NetDueDate,ClearingAccountingDocument,ClearingDate",
)

# A contabilidade guarda a fatura e o ano colados: 5105600789 + 2026
faturas["Chave"] = faturas["SupplierInvoice"] + faturas["FiscalYear"]
partidas = partidas.rename(columns={"OriginalReferenceDocument": "Chave"})
faturas = faturas.merge(partidas, on="Chave", how="left", validate="one_to_one")

print("Faturas:", len(faturas), "| sem partida:", faturas["NetDueDate"].isna().sum())
faturas["Situacao"] = "Pago"
faturas.loc[faturas["ClearingAccountingDocument"] == "", "Situacao"] = "Em aberto"
print(faturas.groupby("Situacao")["InvoiceGrossAmount"].agg(["count", "sum"]))
print(faturas.loc[faturas["SupplierInvoice"] == "5105600789", ["Chave", "NetDueDate", "ClearingDate", "Situacao"]].to_string(index=False))
