"""Módulo 6: a base P2P. Pedido, entrada, fatura e pagamento juntos.

São duas tabelas, cada uma com a sua granularidade:

    base      uma linha por item de pedido
    faturas   uma linha por fatura (inclui as faturas sem pedido)

Para usar em outro arquivo desta pasta:

    from base_p2p import conectar, montar_base

    base, faturas = montar_base(conectar())
"""
import pandas as pd

from cliente_sap import ClienteSAP

ITEM = ["PurchaseOrder", "PurchaseOrderItem"]          # chave do item do pedido
FATURA = ["SupplierInvoice", "FiscalYear"]             # chave da fatura: número e ano

# Tipos de movimento da MIGO que diminuem o recebido
SAIDAS = {"102", "122"}                                # 102 = estorno da entrada, 122 = devolução ao fornecedor
# Tipos de documento que são pagamento de verdade. Confira os da sua empresa.
PAGAMENTOS = {"KZ", "ZP"}


def conectar():
    return ClienteSAP("http://localhost:8000/sap/opu/odata/sap", "aluno", "sap123")


def ler_itens(sap, corte=None):
    """Uma linha por item de pedido, com a data, o fornecedor e o valor."""
    itens = sap.tabela(
        "API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrderItem",
        select="PurchaseOrder,PurchaseOrderItem,Material,PurchaseOrderItemText,OrderQuantity,NetPriceAmount,NetPriceQuantity",
        numeros=["OrderQuantity", "NetPriceAmount", "NetPriceQuantity"],
    )
    pedidos = sap.tabela("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder",
                         select="PurchaseOrder,Supplier,PurchaseOrderDate")
    fornecedores = sap.tabela("API_BUSINESS_PARTNER", "A_Supplier", select="Supplier,SupplierName")
    if corte is not None:
        pedidos = pedidos[pedidos["PurchaseOrderDate"] <= corte]
        itens = itens[itens["PurchaseOrder"].isin(pedidos["PurchaseOrder"])].copy()

    itens["ValorPedido"] = (itens["OrderQuantity"] * itens["NetPriceAmount"] / itens["NetPriceQuantity"]).round(2)
    itens = itens.merge(pedidos, on="PurchaseOrder", how="left", validate="many_to_one")
    return itens.merge(fornecedores, on="Supplier", how="left", validate="many_to_one")


def ler_entradas(sap, corte=None):
    """As entradas da MIGO, resumidas: uma linha por item de pedido."""
    movimentos = sap.tabela(
        "API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem",
        select="MaterialDocument,MaterialDocumentYear,PurchaseOrder,PurchaseOrderItem,GoodsMovementType,"
               "QuantityInEntryUnit,GdsMvtExtAmtInCoCodeCrcy",
        numeros=["QuantityInEntryUnit", "GdsMvtExtAmtInCoCodeCrcy"],
    )
    documentos = sap.tabela("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentHeader",
                            select="MaterialDocument,MaterialDocumentYear,PostingDate")
    movimentos = movimentos.merge(documentos, on=["MaterialDocument", "MaterialDocumentYear"], how="left",
                                  validate="many_to_one")
    if corte is not None:
        movimentos = movimentos[movimentos["PostingDate"] <= corte].copy()

    # A quantidade vem sempre positiva: quem diz se entrou ou saiu é o tipo de movimento
    sinal = movimentos["GoodsMovementType"].isin(SAIDAS).map({True: -1, False: 1})
    movimentos["QtdRecebida"] = movimentos["QuantityInEntryUnit"] * sinal
    movimentos["ValorRecebido"] = movimentos["GdsMvtExtAmtInCoCodeCrcy"] * sinal

    return movimentos.groupby(ITEM, as_index=False).agg(
        QtdRecebida=("QtdRecebida", "sum"),
        ValorRecebido=("ValorRecebido", "sum"),
        UltimaEntrada=("PostingDate", "max"),
    )


def ler_faturas(sap, corte=None):
    """Uma linha por fatura, com o vencimento e a situação do pagamento."""
    faturas = sap.tabela(
        "API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice",
        select="SupplierInvoice,FiscalYear,InvoicingParty,SupplierInvoiceIDByInvcgParty,PostingDate,InvoiceGrossAmount,"
               "PaymentBlockingReason",
        numeros=["InvoiceGrossAmount"],
    )
    partidas = sap.tabela(
        "API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube",
        select="FiscalYear,AccountingDocument,AccountingDocumentType,OriginalReferenceDocument,NetDueDate,"
               "AmountInCompanyCodeCurrency,ClearingAccountingDocument,ClearingDocFiscalYear,ClearingDate,"
               "IsReversal,IsReversed",
        numeros=["AmountInCompanyCodeCurrency"],
    )

    # 1. Fatura -> partida do fornecedor. A chave é o número da fatura colado ao ano
    faturas["Chave"] = faturas["SupplierInvoice"] + faturas["FiscalYear"]
    das_faturas = partidas[partidas["OriginalReferenceDocument"] != ""].rename(columns={"OriginalReferenceDocument": "Chave"})
    faturas = faturas.merge(das_faturas.drop(columns=["FiscalYear", "AccountingDocumentType"]), on="Chave", how="left",
                            validate="one_to_one")
    faturas["ValorLiquido"] = -faturas["AmountInCompanyCodeCurrency"]      # o que devemos vem negativo
    if corte is not None:
        faturas = faturas[faturas["PostingDate"] <= corte].copy()
        depois = faturas["ClearingDate"] > corte                           # naquela data, ainda não tinha sido paga
        faturas.loc[depois, ["ClearingAccountingDocument", "ClearingDocFiscalYear"]] = ""
        faturas.loc[depois, "ClearingDate"] = pd.NaT

    # 2. Partida -> documento de compensação. O tipo diz se foi pagamento ou só um acerto
    tipos = partidas[["AccountingDocument", "FiscalYear", "AccountingDocumentType"]].drop_duplicates()
    tipos.columns = ["ClearingAccountingDocument", "ClearingDocFiscalYear", "TipoCompensacao"]
    faturas = faturas.merge(tipos, on=["ClearingAccountingDocument", "ClearingDocFiscalYear"], how="left",
                            validate="many_to_one")

    # 3. A situação de cada fatura
    faturas["Situacao"] = "Acerto sem banco"
    faturas.loc[faturas["TipoCompensacao"].isin(PAGAMENTOS), "Situacao"] = "Pago"
    faturas.loc[faturas["ClearingAccountingDocument"] == "", "Situacao"] = "Em aberto"
    faturas.loc[faturas["IsReversal"] | faturas["IsReversed"], "Situacao"] = "Estornada"
    return faturas.drop(columns=["Chave", "AmountInCompanyCodeCurrency", "IsReversal", "IsReversed"])


def ler_itens_fatura(sap):
    """Os itens de fatura que apontam para um pedido, como vêm da API."""
    return sap.tabela(
        "API_SUPPLIERINVOICE_PROCESS_SRV", "A_SuplrInvcItemPurOrdRef",
        select="SupplierInvoice,FiscalYear,PurchaseOrder,PurchaseOrderItem,QuantityInPurchaseOrderUnit,SupplierInvoiceItemAmount",
        numeros=["QuantityInPurchaseOrderUnit", "SupplierInvoiceItemAmount"],
    )


def resumir_faturado(itens, faturas):
    """O faturado, resumido: uma linha por item de pedido, com o que foi pago e o que está em aberto."""
    itens = itens.merge(faturas, on=FATURA, how="left", validate="many_to_one")
    itens = itens[itens["Situacao"] != "Estornada"].copy()

    # O pagamento é da fatura inteira. A parte de cada item é proporcional ao valor dele
    total = itens.groupby(FATURA)["SupplierInvoiceItemAmount"].transform("sum")
    peso = (itens["SupplierInvoiceItemAmount"] / total).fillna(0)          # fatura de valor zero: peso zero
    itens["ValorNota"] = peso * itens["InvoiceGrossAmount"]                # na empresa, inclui os impostos da nota
    parte = peso * itens["ValorLiquido"]
    itens["ValorRetido"] = peso * (itens["InvoiceGrossAmount"] - itens["ValorLiquido"])
    itens["ValorPago"] = parte.where(itens["Situacao"] == "Pago", 0)
    itens["ValorAcerto"] = parte.where(itens["Situacao"] == "Acerto sem banco", 0)
    itens["ValorAberto"] = parte.where(itens["Situacao"] == "Em aberto", 0)
    itens["Vencimento"] = itens["NetDueDate"].where(itens["Situacao"] == "Em aberto")
    itens["Pagamento"] = itens["ClearingDate"].where(itens["Situacao"] == "Pago")

    return itens.groupby(ITEM, as_index=False).agg(
        QtdFaturada=("QuantityInPurchaseOrderUnit", "sum"),
        ValorFaturado=("SupplierInvoiceItemAmount", "sum"),
        ValorNota=("ValorNota", "sum"),
        ValorPago=("ValorPago", "sum"),
        ValorAcerto=("ValorAcerto", "sum"),
        ValorRetido=("ValorRetido", "sum"),
        ValorAberto=("ValorAberto", "sum"),
        ProximoVencimento=("Vencimento", "min"),
        UltimaFatura=("PostingDate", "max"),
        UltimoPagamento=("Pagamento", "max"),
    )


def montar_base(sap, corte=None):
    """Devolve (base, faturas).

    corte: monta a base como ela estava naquela data, sem nada do que aconteceu depois (aula 8.6).
    """
    faturas = ler_faturas(sap, corte)
    itens_fatura = ler_itens_fatura(sap)
    if corte is not None:
        itens_fatura = itens_fatura.merge(faturas[FATURA], on=FATURA)      # só os itens das faturas que já existiam
    com_pedido = set(itens_fatura["SupplierInvoice"] + itens_fatura["FiscalYear"])
    faturas["TemPedido"] = (faturas["SupplierInvoice"] + faturas["FiscalYear"]).isin(com_pedido)

    base = ler_itens(sap, corte)
    base = base.merge(ler_entradas(sap, corte), on=ITEM, how="left", validate="one_to_one")
    base = base.merge(resumir_faturado(itens_fatura, faturas), on=ITEM, how="left", validate="one_to_one")

    # Item sem entrada ou sem fatura fica vazio depois do merge. Em valor e quantidade, vazio é zero
    numeros = ["QtdRecebida", "ValorRecebido", "QtdFaturada", "ValorFaturado", "ValorNota",
               "ValorPago", "ValorAcerto", "ValorRetido", "ValorAberto"]
    base[numeros] = base[numeros].fillna(0).round(2)
    return base, faturas


def conferir(base, faturas):
    """Compara a base com os totais de origem. Para tudo se algo não bater."""
    assert not base.duplicated(ITEM).any(), "Item de pedido repetido na base"
    assert not faturas.duplicated(FATURA).any(), "Fatura repetida"

    # O valor das notas na base + as faturas sem pedido = o total das faturas
    validas = faturas[faturas["Situacao"] != "Estornada"]
    com_pedido = base["ValorNota"].sum()
    sem_pedido = validas.loc[~validas["TemPedido"], "InvoiceGrossAmount"].sum()
    total = validas["InvoiceGrossAmount"].sum()
    assert abs(com_pedido + sem_pedido - total) < 1, "A base não fecha com o total das faturas"

    # Pago + acerto + retido + em aberto = o valor das notas
    partes = base[["ValorPago", "ValorAcerto", "ValorRetido", "ValorAberto"]].sum().sum()
    assert abs(partes - com_pedido) < 1, "As partes não fecham com o valor das notas"
    return {"Com pedido": com_pedido, "Sem pedido": sem_pedido, "Total das faturas": total}
