"""Aula 6.3: resumir as entradas por item de pedido e só depois juntar.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from base_p2p import ITEM, conectar, ler_itens

sap = conectar()
itens = ler_itens(sap)
movimentos = sap.tabela(
    "API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem",
    select="PurchaseOrder,PurchaseOrderItem,QuantityInEntryUnit",
    numeros=["QuantityInEntryUnit"],
)

# 1. Resumir: uma linha por item de pedido
entradas = movimentos.groupby(ITEM, as_index=False).agg(QtdRecebida=("QuantityInEntryUnit", "sum"))
print("Entradas:", len(movimentos), "linhas | resumidas:", len(entradas))

# 2. Juntar: agora é um para um
base = itens.merge(entradas, on=ITEM, how="left", validate="one_to_one")
base["QtdRecebida"] = base["QtdRecebida"].fillna(0)       # sem entrada = recebeu zero
print("Base:", len(base), "linhas | R$", round(base["ValorPedido"].sum(), 2))

# 3. A primeira pergunta que a base responde: o que falta chegar?
base["Falta"] = base["OrderQuantity"] - base["QtdRecebida"]
faltando = base[base["Falta"] > 0]
nada = faltando[faltando["QtdRecebida"] == 0]
valor = (faltando["Falta"] * faltando["NetPriceAmount"] / faltando["NetPriceQuantity"]).sum()
print("Itens com algo a receber:", len(faltando), "| sem nenhuma entrada:", len(nada))
print("Valor a receber: R$", round(valor, 2))
