"""Aula 7.4: o aging por fornecedor, e as faturas bloqueadas.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import aging, carregar

base, faturas = carregar()

# 1. O aging por fornecedor
print(aging(faturas).head().to_string())

# 2. Por que não foi pago? Um motivo possível é o bloqueio
vencidas = faturas[faturas["Status"] == "Vencido"].copy()
vencidas["Bloqueada"] = vencidas["PaymentBlockingReason"].ne("").map({True: "sim", False: "não"})
print(vencidas.groupby("Bloqueada")["ValorLiquido"].agg(["count", "sum"]))

# 3. A lista para trabalhar: as mais atrasadas primeiro
colunas = ["Fornecedor", "SupplierInvoice", "DiasAtraso", "ValorLiquido", "Bloqueada"]
print(vencidas.sort_values("DiasAtraso", ascending=False)[colunas].head().to_string(index=False))
