"""Aula 2.6: juntar tabelas pela chave com o merge, o PROCV do pandas.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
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


# Três tabelas, de três APIs
itens = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrderItem",
               "PurchaseOrder,PurchaseOrderItem,Material,OrderQuantity,NetPriceAmount")
pedidos = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", "PurchaseOrder,Supplier")
fornecedores = buscar("API_BUSINESS_PARTNER", "A_Supplier", "Supplier,SupplierName")

itens["Valor"] = itens["OrderQuantity"].astype(float) * itens["NetPriceAmount"].astype(float)
print("Itens:", len(itens), "| Pedidos:", len(pedidos), "| Fornecedores:", len(fornecedores))

# 1. Item -> pedido: traz o fornecedor de cada item (chave: PurchaseOrder)
base = itens.merge(pedidos, on="PurchaseOrder", how="left")

# 2. Pedido -> fornecedor: traz o nome (chave: Supplier)
base = base.merge(fornecedores, on="Supplier", how="left")
print(base[["PurchaseOrder", "Material", "Supplier", "SupplierName", "Valor"]].head())

# 3. Conferência: alguma linha ficou sem nome? (o #N/D do PROCV vira NaN)
print("Linhas sem fornecedor:", base["SupplierName"].isna().sum())

# 4. Agora dá para agrupar pelo nome do fornecedor (aula 2.5)
por_fornecedor = base.groupby("SupplierName")["Valor"].sum().sort_values(ascending=False)
print(por_fornecedor.round(2).head())
