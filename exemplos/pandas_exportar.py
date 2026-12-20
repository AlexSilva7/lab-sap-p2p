"""Aula 2.7: levar os resultados para o Excel com o to_excel.

Precisa da API mock no ar (python -m mock_s4, em outro terminal)
e da biblioteca openpyxl (já está no requirements.txt).
"""
import pandas as pd
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")


def buscar(servico, entidade, campos):
    """Busca uma entidade da API e devolve um DataFrame (sem a coluna __metadata)."""
    resposta = requests.get(
        f"{BASE}/{servico}/{entidade}",
        auth=AUTH,
        params={"$select": campos, "$format": "json"},
    )
    return pd.DataFrame(resposta.json()["d"]["results"]).drop(columns="__metadata")


# A base da aula 2.6: itens com o nome do fornecedor
itens = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrderItem",
               "PurchaseOrder,PurchaseOrderItem,Material,PurchaseOrderItemText,OrderQuantity,NetPriceAmount")
pedidos = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", "PurchaseOrder,Supplier")
fornecedores = buscar("API_BUSINESS_PARTNER", "A_Supplier", "Supplier,SupplierName")

itens["OrderQuantity"] = itens["OrderQuantity"].astype(float)
itens["NetPriceAmount"] = itens["NetPriceAmount"].astype(float)
itens["Valor"] = (itens["OrderQuantity"] * itens["NetPriceAmount"]).round(2)
base = itens.merge(pedidos, on="PurchaseOrder", how="left").merge(fornecedores, on="Supplier", how="left")

# Um resumo por fornecedor (aula 2.5), com nomes de coluna em português
resumo = (
    base.groupby("SupplierName")
    .agg(total=("Valor", "sum"), itens=("Valor", "count"))
    .round(2)
    .sort_values("total", ascending=False)
    .reset_index()                                  # o nome do fornecedor volta a ser coluna
    .rename(columns={"SupplierName": "Fornecedor", "total": "Total (R$)", "itens": "Itens"})
)

# 1. Uma aba só: to_excel. index=False para não gravar a coluna do índice
resumo.to_excel("resumo_fornecedores.xlsx", index=False)

# 2. Várias abas no mesmo arquivo: ExcelWriter
with pd.ExcelWriter("relatorio_compras.xlsx") as arquivo:
    resumo.to_excel(arquivo, sheet_name="Por fornecedor", index=False)
    base.to_excel(arquivo, sheet_name="Itens", index=False)

# 3. CSV para o Excel em português: ponto e vírgula e vírgula decimal
resumo.to_csv("resumo_fornecedores.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

print("Gerados: resumo_fornecedores.xlsx, relatorio_compras.xlsx e resumo_fornecedores.csv")
print(resumo.head())
