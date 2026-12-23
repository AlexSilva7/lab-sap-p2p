"""Aula 8.2: as faturas a vencer, semana a semana.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import carregar

base, faturas = carregar()

# Só o que ainda vai vencer e não está bloqueado
a_vencer = faturas[(faturas["Status"] == "A vencer") & (faturas["PaymentBlockingReason"] == "")].copy()

# A segunda-feira da semana do vencimento
a_vencer["Semana"] = a_vencer["NetDueDate"].dt.to_period("W").dt.start_time

print(a_vencer.groupby("Semana")["ValorLiquido"].agg(["count", "sum"]))
print(f"Total: {len(a_vencer)} faturas, R$ {a_vencer['ValorLiquido'].sum():,.2f}")
