"""Aula 9.5: faturas lançadas sem pedido de compra.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from controles import carregar_controles, sem_pedido

base, faturas, itens = carregar_controles()
avulsas = sem_pedido(faturas)
total = faturas["InvoiceGrossAmount"].sum()
print(f"{len(avulsas)} faturas, R$ {avulsas['ValorLiquido'].sum():,.2f} ({avulsas['InvoiceGrossAmount'].sum() / total:.1%} do total)")
print(avulsas.groupby("Status")["ValorLiquido"].agg(["count", "sum"]))

# Estes fornecedores costumam vender com pedido?
pedidos = base.groupby("Supplier")["PurchaseOrder"].nunique()
avulsas = avulsas.assign(Pedidos=avulsas["InvoicingParty"].map(pedidos).fillna(0).astype(int))
print(avulsas[["SupplierInvoice", "Fornecedor", "ValorLiquido", "Status", "Pedidos"]].to_string(index=False))

# Com um fornecedor autorizado, a fatura dele sai da lista
print("Autorizando um fornecedor:", len(sem_pedido(faturas, permitidos={avulsas["InvoicingParty"].iloc[0]})))
