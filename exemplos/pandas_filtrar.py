"""Aula 2.4: filtrar e ordenar os itens de pedido, como o filtro do Excel.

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
df = pd.DataFrame(resposta.json()["d"]["results"]).drop(columns="__metadata")
df["OrderQuantity"] = df["OrderQuantity"].astype(float)
df["NetPriceAmount"] = df["NetPriceAmount"].astype(float)
df["Valor"] = df["OrderQuantity"] * df["NetPriceAmount"]

# 1. A comparação gera uma coluna de True e False (a máscara)
mascara = df["Valor"] > 20000
print(mascara.head())

# 2. Filtrar: ficam só as linhas em que a máscara é True
grandes = df[mascara]
print("Itens acima de R$ 20 mil:", len(grandes))

# 3. Filtro de texto: == compara (o = sozinho guarda um valor)
luvas = df[df["Material"] == "MAT-0042"]
print("Itens de luva:", len(luvas))

# 4. Duas condições: & (e), | (ou). Cada condição entre parênteses
filtro = (df["Material"] == "MAT-0103") & (df["OrderQuantity"] >= 3000)
print("MAT-0103 com 3000 ou mais:", len(df[filtro]))

# 5. Vários valores de uma vez, como marcar caixas no filtro do Excel
alguns = df[df["Material"].isin(["MAT-0042", "MAT-0103"])]
print("Luvas ou MAT-0103:", len(alguns))

# 6. Ordenar do maior para o menor e ver os 5 maiores, só com as colunas que importam
top5 = df.sort_values("Valor", ascending=False).head(5)
print(top5[["PurchaseOrder", "Material", "Valor"]])
