"""Aula 7.1: pago, a vencer e vencido.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from base_p2p import conectar, montar_base

# A data de corte. Na sua empresa: pd.Timestamp.today().normalize()
HOJE = pd.Timestamp("2026-11-30")

base, faturas = montar_base(conectar())

# Quem está em aberto se divide em dois: no prazo ou atrasado
aberta = faturas["Situacao"] == "Em aberto"
atrasada = faturas["NetDueDate"] < HOJE

faturas["Status"] = faturas["Situacao"]
faturas.loc[aberta, "Status"] = "A vencer"
faturas.loc[aberta & atrasada, "Status"] = "Vencido"

print(faturas.groupby("Status")["ValorLiquido"].agg(["count", "sum"]))

# Desafio: quanto vence nos próximos 7 dias?
limite = HOJE + pd.Timedelta(days=7)
proximas = faturas[(faturas["Status"] == "A vencer") & (faturas["NetDueDate"] <= limite)]
print(f"Próximos 7 dias: {len(proximas)} faturas, R$ {proximas['ValorLiquido'].sum():,.2f}")
