"""Aula 9.3: itens de pedido com quantidade cobrada maior que a recebida.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from controles import carregar_controles, cobrado_a_mais

base, faturas, itens = carregar_controles()
excesso = cobrado_a_mais(base, itens)
print(f"{len(excesso)} itens, R$ {excesso['ValorExcesso'].sum():,.2f} cobrados sem ter chegado")
print(excesso[["PurchaseOrder", "PurchaseOrderItem", "QtdRecebida", "Cobrada", "ValorExcesso"]].to_string(index=False))

# De onde vem o excesso? Abra as faturas de um dos pedidos
pedido = itens[itens["PurchaseOrder"] == "4500001043"]
print(pedido[["SupplierInvoice", "SupplierInvoiceIDByInvcgParty", "PostingDate", "PurchaseOrderItem",
              "QuantityInPurchaseOrderUnit"]].to_string(index=False))
