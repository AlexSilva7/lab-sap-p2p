"""Aula 8.5: a projeção de caixa, por semana e por mês.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from forecast import por_mes, por_semana, projetar
from pagamentos import carregar

base, faturas = carregar()
previsto, pendencias = projetar(base, faturas)

print(por_semana(previsto).to_string())
print()
print(por_mes(previsto).to_string())
print()
print(pendencias.groupby("Motivo")["Valor"].agg(["count", "sum"]))
print()
print(f"Previsto + pendências: R$ {previsto['Valor'].sum() + pendencias['Valor'].sum():,.2f}")
