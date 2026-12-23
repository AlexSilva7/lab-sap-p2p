"""Casos do dia a dia que atrapalham a soma: estorno, devolução, imposto retido e adiantamento.

São 5 pedidos a mais, incluídos só com a opção --casos (módulo 6). Os outros dados não mudam.

  4500002001  entrada lançada errada, estornada (102) e lançada de novo
  4500002002  parte da mercadoria devolvida ao fornecedor (122)
  4500002003  fatura estornada e lançada de novo
  4500002004  serviço com imposto retido: o fornecedor recebe menos que o valor da nota
  4500002005  fatura quitada com um adiantamento, sem nova saída do banco
"""
from datetime import date, timedelta
from decimal import Decimal

EMPRESA, CENTRO, MOEDA, ANO = "1000", "1010", "BRL", "2026"


def incluir_casos(T):
    def pedido(po, sup, dt, mat, desc, un, qtd, preco, dias):
        T["A_PurchaseOrder"].append(dict(
            PurchaseOrder=po, CompanyCode=EMPRESA, PurchaseOrderType="NB", Supplier=sup,
            PurchasingOrganization="1000", PurchasingGroup="001", PurchaseOrderDate=dt, DocumentCurrency=MOEDA,
            PaymentTerms=f"Z0{dias}", CreatedByUser="B.SOUZA", CreationDate=dt))
        T["A_PurchaseOrderItem"].append(dict(
            PurchaseOrder=po, PurchaseOrderItem="10", Material=mat, PurchaseOrderItemText=desc, Plant=CENTRO,
            OrderQuantity=Decimal(qtd), PurchaseOrderQuantityUnit=un, NetPriceAmount=Decimal(preco),
            NetPriceQuantity=Decimal(1), DocumentCurrency=MOEDA, PurchaseRequisition="", PurchaseRequisitionItem="",
            IsCompletelyDelivered=True, IsFinallyInvoiced=True))

        def entrada(doc, d, movimento, q):
            T["A_MaterialDocumentHeader"].append(dict(
                MaterialDocumentYear=ANO, MaterialDocument=doc, DocumentDate=d, PostingDate=d,
                MaterialDocumentHeaderText=f"Pedido {po}", CreatedByUser="R.FISCAL"))
            T["A_MaterialDocumentItem"].append(dict(
                MaterialDocumentYear=ANO, MaterialDocument=doc, MaterialDocumentItem="1", Material=mat, Plant=CENTRO,
                GoodsMovementType=movimento, QuantityInEntryUnit=Decimal(q), EntryUnit=un, PurchaseOrder=po,
                PurchaseOrderItem="10", Supplier=sup, GdsMvtExtAmtInCoCodeCrcy=Decimal(preco) * q,
                CompanyCodeCurrency=MOEDA))

        def fatura(inv, fi, d, nf, q, compensa, d_comp, retido="0.00", estorno=False, estornada=False):
            valor = Decimal(preco) * q
            T["A_SupplierInvoice"].append(dict(
                SupplierInvoice=inv, FiscalYear=ANO, CompanyCode=EMPRESA, DocumentDate=d, PostingDate=d,
                InvoicingParty=sup, SupplierInvoiceIDByInvcgParty=nf, DocumentCurrency=MOEDA,
                InvoiceGrossAmount=valor, PaymentTerms=f"Z0{dias}", DueCalculationBaseDate=d,
                PaymentBlockingReason="", SupplierInvoiceStatus="5"))
            T["A_SuplrInvcItemPurOrdRef"].append(dict(
                SupplierInvoice=inv, FiscalYear=ANO, SupplierInvoiceItem="000001", PurchaseOrder=po,
                PurchaseOrderItem="10", Plant=CENTRO, QuantityInPurchaseOrderUnit=Decimal(q),
                PurchaseOrderQuantityUnit=un, SupplierInvoiceItemAmount=valor, DocumentCurrency=MOEDA,
                ReferenceDocument="", ReferenceDocumentFiscalYear=""))
            liquido = valor - Decimal(retido)
            partida(fi, "1", "RE", d, d + timedelta(days=int(dias)), liquido if estorno else -liquido, compensa, d_comp,
                    origem=inv + ANO, nf=nf, IsReversal=estorno, IsReversed=estornada)

        return entrada, fatura

    def partida(doc, item, tipo, d, venc, valor, compensa, d_comp, origem="", nf="", sup=None, **marcas):
        T["A_OperationalAcctgDocItemCube"].append(dict(
            CompanyCode=EMPRESA, FiscalYear=ANO, AccountingDocument=doc, AccountingDocumentItem=item,
            AccountingDocumentType=tipo, FinancialAccountType="K",
            Supplier=sup or T["A_PurchaseOrder"][-1]["Supplier"], PostingDate=d, DocumentDate=d, NetDueDate=venc,
            DebitCreditCode="H" if valor < 0 else "S", AmountInCompanyCodeCurrency=valor, CompanyCodeCurrency=MOEDA,
            PaymentTerms="", OriginalReferenceDocument=origem, DocumentReferenceID=nf,
            ClearingAccountingDocument=compensa, ClearingDate=d_comp, **marcas))

    # 1. Entrada estornada: 101, 102 e 101 de novo
    entrada, fatura = pedido("4500002001", "100045", date(2026, 6, 1), "MAT-0007", "Óculos de segurança", "UN", 100, "20.00", "30")
    entrada("5000006001", date(2026, 6, 9), "101", 100)
    entrada("5000006002", date(2026, 6, 9), "102", 100)
    entrada("5000006003", date(2026, 6, 10), "101", 100)
    fatura("5105602001", "5100002001", date(2026, 6, 11), "NF-002001", 100, "2000002001", date(2026, 7, 10))
    partida("2000002001", "1", "KZ", date(2026, 7, 10), date(2026, 7, 10), Decimal("2000.00"), "2000002001", date(2026, 7, 10), nf="F110")

    # 2. Devolução: chegaram 200, voltaram 20, e o fornecedor cobrou 180
    entrada, fatura = pedido("4500002002", "100045", date(2026, 6, 8), "MAT-0042", "Luva de proteção", "UN", 200, "12.50", "30")
    entrada("5000006004", date(2026, 6, 16), "101", 200)
    entrada("5000006005", date(2026, 6, 17), "122", 20)
    fatura("5105602002", "5100002002", date(2026, 6, 19), "NF-002002", 180, "2000002002", date(2026, 7, 17))
    partida("2000002002", "1", "KZ", date(2026, 7, 17), date(2026, 7, 17), Decimal("2250.00"), "2000002002", date(2026, 7, 17), nf="F110")

    # 3. Fatura estornada: a original e o estorno se compensam, e a fatura é lançada de novo
    entrada, fatura = pedido("4500002003", "100045", date(2026, 7, 1), "MAT-0201", "Disco de corte 7 pol", "UN", 400, "10.00", "30")
    entrada("5000006006", date(2026, 7, 8), "101", 400)
    fatura("5105602003", "5100002003", date(2026, 7, 10), "NF-002003", 400, "5100002004", date(2026, 7, 13), estornada=True)
    fatura("5105602004", "5100002004", date(2026, 7, 13), "NF-002003", 400, "5100002004", date(2026, 7, 13), estorno=True)
    fatura("5105602005", "5100002005", date(2026, 7, 13), "NF-002003", 400, "2000002003", date(2026, 8, 11))
    partida("2000002003", "1", "KZ", date(2026, 8, 11), date(2026, 8, 11), Decimal("4000.00"), "2000002003", date(2026, 8, 11), nf="F110")

    # 4. Imposto retido: a nota é de 8.000, o fornecedor recebe 7.880
    entrada, fatura = pedido("4500002004", "100045", date(2026, 8, 3), "", "Treinamento de segurança", "VAL", 1, "8000.00", "30")
    entrada("5000006007", date(2026, 8, 12), "101", 1)
    fatura("5105602006", "5100002006", date(2026, 8, 13), "NF-002004", 1, "2000002004", date(2026, 9, 11), retido="120.00")
    partida("2000002004", "1", "KZ", date(2026, 9, 11), date(2026, 9, 11), Decimal("7880.00"), "2000002004", date(2026, 9, 11), nf="F110")

    # 5. Adiantamento: pago antes, e depois a fatura é compensada com ele por um documento AB, sem banco
    entrada, fatura = pedido("4500002005", "100045", date(2026, 9, 1), "MAT-0103", "Chapa de aço 2 mm", "KG", 600, "10.00", "30")
    partida("2000002005", "1", "KZ", date(2026, 9, 4), date(2026, 9, 4), Decimal("6000.00"), "0100000001", date(2026, 9, 18), nf="ADIANTAMENTO")
    entrada("5000006008", date(2026, 9, 15), "101", 600)
    fatura("5105602007", "5100002007", date(2026, 9, 17), "NF-002005", 600, "0100000001", date(2026, 9, 18))
    partida("0100000001", "1", "AB", date(2026, 9, 18), date(2026, 9, 18), Decimal("6000.00"), "0100000001", date(2026, 9, 18))
    partida("0100000001", "2", "AB", date(2026, 9, 18), date(2026, 9, 18), Decimal("-6000.00"), "0100000001", date(2026, 9, 18))
