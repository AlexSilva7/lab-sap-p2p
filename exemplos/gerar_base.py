"""Aula 6.7: montar a base, conferir os totais e salvar em Excel.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from base_p2p import conectar, conferir, montar_base

base, faturas = montar_base(conectar())

# 1. Conferir antes de usar
print("Itens de pedido:", len(base), "| Faturas:", len(faturas))
for nome, valor in conferir(base, faturas).items():
    print(f"{nome:20} R$ {valor:15,.2f}")

# 2. Salvar: uma aba para cada granularidade
with pd.ExcelWriter("base_p2p.xlsx") as arquivo:
    base.to_excel(arquivo, sheet_name="Itens de pedido", index=False)
    faturas.to_excel(arquivo, sheet_name="Faturas", index=False)
print("Gerado: base_p2p.xlsx")

# 3. O fluxo inteiro, em uma soma por etapa
for etapa in ["ValorPedido", "ValorRecebido", "ValorFaturado", "ValorPago", "ValorAberto"]:
    print(f"{etapa:20} R$ {base[etapa].sum():15,.2f}")

# 4. Desafio: itens que já chegaram e ainda não foram totalmente cobrados
print("Recebidos e não cobrados:", (base["QtdRecebida"] > base["QtdFaturada"]).sum())
