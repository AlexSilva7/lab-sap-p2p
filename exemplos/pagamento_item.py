"""Aula 6.5: levar o pagamento da fatura até o item do pedido.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from base_p2p import FATURA, conectar, ler_faturas, ler_itens_fatura, montar_base

sap = conectar()
faturas = ler_faturas(sap)                                # uma linha por fatura (aula 6.4)
itens = ler_itens_fatura(sap)                              # os itens de cada fatura
itens = itens.merge(faturas, on=FATURA, how="left", validate="many_to_one")

# O peso do item: o valor dele dividido pelo total dos itens da mesma fatura
total = itens.groupby(FATURA)["SupplierInvoiceItemAmount"].transform("sum")
itens["Peso"] = itens["SupplierInvoiceItemAmount"] / total
itens["Parte"] = itens["Peso"] * itens["ValorLiquido"]    # a parte do item no valor a pagar
print(itens.loc[itens["PurchaseOrder"] == "4500001419",
                ["SupplierInvoice", "PurchaseOrderItem", "Peso", "Parte", "Situacao"]].round(2).to_string(index=False))

# A base completa: pedido, entrada, fatura e pagamento, uma linha por item de pedido
base, faturas = montar_base(sap)
print(base.loc[base["PurchaseOrder"].isin(["4500001234", "4500001419"]),
               ["PurchaseOrder", "PurchaseOrderItem", "ValorPedido", "ValorRecebido", "ValorFaturado",
                "ValorPago", "ValorAberto"]].to_string(index=False))
