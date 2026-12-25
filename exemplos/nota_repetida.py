"""Aula 9.4: a mesma nota fiscal lançada duas vezes.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from controles import carregar_controles, limpar_nota, notas_repetidas

# O mesmo número, digitado de três jeitos
print(limpar_nota(pd.Series(["NF-001037", "001037", "1037"])).tolist())

base, faturas, itens = carregar_controles()
repetidas = notas_repetidas(faturas)
print(f"{len(repetidas)} notas repetidas, R$ {repetidas['ValorLiquido'].sum():,.2f}")
print(repetidas[["Fornecedor", "NotaLimpa", "Primeira", "SupplierInvoice", "ValorLiquido", "Status"]].to_string(index=False))

# Uma segunda rede: mesmo fornecedor e mesmo valor, com qualquer número de nota. É só uma suspeita
com_valor = faturas[faturas["ValorLiquido"] > 0]
iguais = com_valor[com_valor.duplicated(["InvoicingParty", "ValorLiquido"])]
novas = iguais[~iguais["SupplierInvoice"].isin(repetidas["SupplierInvoice"])]
print("Mesmo valor, com outro número de nota:", len(novas))

# O caso que o controle de quantidade não viu
pedido = base[base["PurchaseOrder"] == "4500001228"]
print(pedido[["PurchaseOrder", "PurchaseOrderItem", "QtdRecebida", "QtdFaturada"]].to_string(index=False))
