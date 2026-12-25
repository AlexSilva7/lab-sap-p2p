"""Aula 9.1: a conferência de três pontas. Pedido, entrada e fatura contam a mesma história?

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from controles import tres_pontas
from pagamentos import carregar

base, faturas = carregar()
base["Conferencia"] = tres_pontas(base)
print(base["Conferencia"].value_counts().to_string())

com_fatura = base[base["Conferencia"] != "Sem fatura"]
print(f"Batem: {(com_fatura['Conferencia'] == 'Bate').mean():.0%} dos {len(com_fatura)} itens com fatura")
