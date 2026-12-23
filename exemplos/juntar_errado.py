"""Aula 6.2: o merge que multiplica linhas, e como o validate avisa.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from base_p2p import ITEM, conectar, ler_itens

sap = conectar()
itens = ler_itens(sap)
entradas = sap.tabela("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem",
                      select="MaterialDocument,PurchaseOrder,PurchaseOrderItem")
faturas = sap.tabela("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SuplrInvcItemPurOrdRef",
                     select="SupplierInvoice,PurchaseOrder,PurchaseOrderItem")

# O jeito errado: juntar tudo direto
errado = itens.merge(entradas, on=ITEM, how="left").merge(faturas, on=ITEM, how="left")

print(f"Só os itens:   {len(itens)} linhas | R$ {itens['ValorPedido'].sum():,.2f}")
print(f"Tudo junto:    {len(errado)} linhas | R$ {errado['ValorPedido'].sum():,.2f}")

# Um pedido com duas entregas e duas faturas: 1 item vira 2 x 2 = 4 linhas
print(errado.loc[errado["PurchaseOrder"] == "4500001098",
                 ["PurchaseOrder", "MaterialDocument", "SupplierInvoice", "ValorPedido"]].to_string(index=False))

# O validate confere a chave antes de juntar
try:
    itens.merge(entradas, on=ITEM, how="left", validate="one_to_one")
except ValueError as erro:                          # o MergeError do pandas é um ValueError
    print("O pandas avisou:", str(erro).splitlines()[0])
