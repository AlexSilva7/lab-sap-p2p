"""Aula 5.8: o cliente em ação. Fornecedores com mais valor em aberto, em poucas linhas.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from cliente_sap import ClienteSAP

sap = ClienteSAP("http://localhost:8000/sap/opu/odata/sap", "aluno", "sap123")

partidas = sap.tabela(
    "API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube",
    filter="AccountingDocumentType eq 'RE' and ClearingAccountingDocument eq ''",
    select="Supplier,NetDueDate,AmountInCompanyCodeCurrency",
    numeros=["AmountInCompanyCodeCurrency"],
)
fornecedores = sap.tabela("API_BUSINESS_PARTNER", "A_Supplier", select="Supplier,SupplierName")

df = partidas.merge(fornecedores, on="Supplier", how="left", validate="many_to_one")
df["Valor"] = -df["AmountInCompanyCodeCurrency"]      # na contabilidade, o que devemos vem negativo

print("Faturas em aberto:", len(df))
print(df.groupby("SupplierName")["Valor"].sum().sort_values(ascending=False).head(5))
