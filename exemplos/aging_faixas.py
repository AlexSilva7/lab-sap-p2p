"""Aula 7.3: o aging, as faturas vencidas por faixa de atraso.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from pagamentos import HOJE, carregar

base, faturas = carregar()
vencidas = faturas[faturas["Status"] == "Vencido"].copy()

# 1. Os dias de atraso
vencidas["DiasAtraso"] = (HOJE - vencidas["NetDueDate"]).dt.days

# 2. Cada fatura na sua faixa
vencidas["Faixa"] = pd.cut(
    vencidas["DiasAtraso"],
    bins=[0, 30, 60, 90, 180, float("inf")],
    labels=["1 a 30", "31 a 60", "61 a 90", "91 a 180", "mais de 180"],
)

# 3. Quantas faturas e quanto valor em cada faixa
resumo = vencidas.groupby("Faixa", observed=False)["ValorLiquido"].agg(["count", "sum"])
print(resumo)
print("Total:", resumo["count"].sum(), "faturas, R$", f"{resumo['sum'].sum():,.2f}")
