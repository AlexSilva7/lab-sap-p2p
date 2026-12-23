"""Aula 8.4: o que foi pedido e ainda não chegou. Estimar entrega, fatura e vencimento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from forecast import estimar_prazos, pedidos_a_receber
from pagamentos import carregar

base, faturas = carregar()
prazos = estimar_prazos(base, faturas)
print(f"Entrega: {prazos['entrega']:.0f} dias | Fatura: {prazos['fatura']:.0f} dias")

a_receber = pedidos_a_receber(base, prazos)
print(f"{len(a_receber)} itens, R$ {a_receber['Valor'].sum():,.2f}")
print(a_receber.sort_values("Valor", ascending=False).drop(columns="Origem").head().to_string(index=False))
