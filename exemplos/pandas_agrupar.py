"""Aula 2.5: agrupar e totalizar, a tabela dinâmica do pandas.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd
import requests

URL = "http://localhost:8000/sap/opu/odata/sap/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrderItem"

resposta = requests.get(
    URL,
    auth=("aluno", "sap123"),
    params={
        "$select": "PurchaseOrder,Material,PurchaseOrderItemText,OrderQuantity,NetPriceAmount,IsCompletelyDelivered",
        "$format": "json",
    },
)
df = pd.DataFrame(resposta.json()["d"]["results"]).drop(columns="__metadata")
df["OrderQuantity"] = df["OrderQuantity"].astype(float)
df["NetPriceAmount"] = df["NetPriceAmount"].astype(float)
df["Valor"] = df["OrderQuantity"] * df["NetPriceAmount"]

# 1. groupby: um total por material, como uma tabela dinâmica com uma linha por material
por_material = df.groupby("PurchaseOrderItemText")["Valor"].sum()
print(por_material.sort_values(ascending=False).head())

# 2. Vários cálculos de uma vez: soma, contagem e média
resumo = df.groupby("PurchaseOrderItemText").agg(
    total=("Valor", "sum"),
    itens=("Valor", "count"),
    preco_medio=("NetPriceAmount", "mean"),
)
print(resumo.sort_values("total", ascending=False).round(2).head())

# 3. pivot_table: linhas por material, colunas por "já foi todo entregue?"
dinamica = pd.pivot_table(
    df,
    index="PurchaseOrderItemText",
    columns="IsCompletelyDelivered",
    values="Valor",
    aggfunc="sum",
    fill_value=0,
)
print(dinamica.round(2).head())
