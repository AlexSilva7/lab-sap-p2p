"""Aula 2.3: do JSON da API para uma tabela do pandas.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd
import requests

URL = "http://localhost:8000/sap/opu/odata/sap/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrderItem"

resposta = requests.get(
    URL,
    auth=("aluno", "sap123"),
    params={
        "$select": "PurchaseOrder,PurchaseOrderItem,Material,OrderQuantity,NetPriceAmount",
        "$format": "json",
    },
)
itens = resposta.json()["d"]["results"]      # uma lista de dicionários (aula 2.2)

# DataFrame: a tabela do pandas. Cada dicionário vira uma linha
df = pd.DataFrame(itens)
df = df.drop(columns="__metadata")            # coluna técnica do OData, não precisamos dela

print(df.head())                              # as 5 primeiras linhas
print("Linhas e colunas:", df.shape)
print(df.dtypes)                              # o tipo de cada coluna: str (ou object, no pandas 2) = texto

# Os números chegam como texto: converta as colunas de uma vez
df["OrderQuantity"] = df["OrderQuantity"].astype(float)
df["NetPriceAmount"] = df["NetPriceAmount"].astype(float)

# Uma coluna nova, calculada para todas as linhas, sem arrastar fórmula
df["Valor"] = df["OrderQuantity"] * df["NetPriceAmount"]
print(df[["PurchaseOrder", "Material", "Valor"]].head())
print("Total dos itens:", round(df["Valor"].sum(), 2))
