"""Aula 9.2: faturas que cobram um preço maior que o do pedido.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from controles import carregar_controles, preco_divergente

base, faturas, itens = carregar_controles()
diferentes = preco_divergente(itens).merge(faturas, on=["SupplierInvoice", "FiscalYear"])
print(f"{len(diferentes)} faturas, R$ {diferentes['Diferenca'].sum():,.2f} cobrados a mais")
print(diferentes[["SupplierInvoice", "Fornecedor", "Esperado", "Diferenca", "Percentual"]].head().to_string(index=False))

# Quais o SAP segurou, e quais passaram?
diferentes["Bloqueada"] = diferentes["PaymentBlockingReason"] != ""
print(diferentes.groupby(["Bloqueada", "Status"])["Diferenca"].agg(["count", "sum"]))

# E se o limite fosse só 10%, sem olhar o valor?
frouxo = preco_divergente(itens, percentual=10, valor=float("inf"))
print(f"Só com 10%: {len(frouxo)} faturas, R$ {frouxo['Diferenca'].sum():,.2f}")
