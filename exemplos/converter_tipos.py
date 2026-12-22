"""Aula 5.6: transformar os textos do OData em datas e números de verdade.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")

resposta = requests.get(
    f"{BASE}/API_OPLACCTGDOCITEMCUBE_SRV/A_OperationalAcctgDocItemCube",
    auth=AUTH,
    timeout=30,
    params={
        "$filter": "AccountingDocumentType eq 'RE'",     # só as faturas, sem os pagamentos
        "$select": "AccountingDocument,Supplier,NetDueDate,ClearingDate,AmountInCompanyCodeCurrency",
        "$format": "json",
    },
)
resposta.raise_for_status()
df = pd.DataFrame(resposta.json()["d"]["results"]).drop(columns="__metadata")
print(df.head(3).to_string())


def para_data(coluna):
    """/Date(1772668800000)/ vira 2026-03-05. Vazio continua vazio (NaT)."""
    milissegundos = coluna.str.extract(r"(-?\d+)")[0]       # só o número
    return pd.to_datetime(pd.to_numeric(milissegundos), unit="ms")


df["NetDueDate"] = para_data(df["NetDueDate"])
df["ClearingDate"] = para_data(df["ClearingDate"])
df["AmountInCompanyCodeCurrency"] = pd.to_numeric(df["AmountInCompanyCodeCurrency"])
# AccountingDocument e Supplier são códigos: continuam como texto

print(df.head(3).to_string())
print(df.dtypes)

# Com data de verdade, dá para agrupar por mês de vencimento
por_mes = df.groupby(df["NetDueDate"].dt.strftime("%Y-%m"))["AmountInCompanyCodeCurrency"].sum()
print(por_mes)
