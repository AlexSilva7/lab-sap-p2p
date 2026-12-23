"""Catálogo dos serviços OData que a mock imita.

Os nomes de serviço, de entidade e de campo seguem as APIs padrão do S/4HANA
publicadas no SAP Business Accelerator Hub (conferidos com os modelos oficiais
que a SAP distribui no SAP Cloud SDK). A mock implementa só a leitura (GET)
e só os campos que o curso usa.

Tipos: s = texto, d = data, n = número decimal, b = sim/não
"""

SERVICOS = {
    "API_BUSINESS_PARTNER": {
        "descricao": "Fornecedores",
        "entidades": {
            "A_Supplier": {
                "chave": ["Supplier"],
                "campos": {
                    "Supplier": "s", "SupplierName": "s", "SupplierAccountGroup": "s", "TaxNumber1": "s",
                    "CreationDate": "d", "PaymentIsBlockedForSupplier": "b",
                },
                "nav": {},
            },
        },
    },
    "API_PURCHASEREQ_PROCESS_SRV": {
        "descricao": "Requisições de compra (ME51N)",
        "entidades": {
            "A_PurchaseRequisitionHeader": {
                "chave": ["PurchaseRequisition"],
                "campos": {
                    "PurchaseRequisition": "s", "PurchaseRequisitionType": "s",
                    "PurReqnDescription": "s",
                },
                "nav": {"to_PurchaseReqnItem": ("A_PurchaseRequisitionItem", ["PurchaseRequisition"])},
            },
            "A_PurchaseRequisitionItem": {
                "chave": ["PurchaseRequisition", "PurchaseRequisitionItem"],
                "campos": {
                    "PurchaseRequisition": "s", "PurchaseRequisitionItem": "s", "Material": "s",
                    "PurchaseRequisitionItemText": "s", "Plant": "s", "CompanyCode": "s",
                    "RequestedQuantity": "n", "BaseUnit": "s", "PurchaseRequisitionPrice": "n",
                    "PurReqnItemCurrency": "s", "RequisitionerName": "s", "CreationDate": "d",
                    "DeliveryDate": "d", "PurchasingDocument": "s", "PurchasingDocumentItem": "s",
                },
                "nav": {},
            },
        },
    },
    "API_PURCHASEORDER_PROCESS_SRV": {
        "descricao": "Pedidos de compra (ME21N)",
        "entidades": {
            "A_PurchaseOrder": {
                "chave": ["PurchaseOrder"],
                "campos": {
                    "PurchaseOrder": "s", "CompanyCode": "s", "PurchaseOrderType": "s", "Supplier": "s",
                    "PurchasingOrganization": "s", "PurchasingGroup": "s", "PurchaseOrderDate": "d",
                    "DocumentCurrency": "s", "PaymentTerms": "s", "CreatedByUser": "s", "CreationDate": "d",
                },
                "nav": {"to_PurchaseOrderItem": ("A_PurchaseOrderItem", ["PurchaseOrder"])},
            },
            "A_PurchaseOrderItem": {
                "chave": ["PurchaseOrder", "PurchaseOrderItem"],
                "campos": {
                    "PurchaseOrder": "s", "PurchaseOrderItem": "s", "Material": "s",
                    "PurchaseOrderItemText": "s", "Plant": "s", "OrderQuantity": "n",
                    "PurchaseOrderQuantityUnit": "s", "NetPriceAmount": "n", "NetPriceQuantity": "n",
                    "DocumentCurrency": "s", "PurchaseRequisition": "s", "PurchaseRequisitionItem": "s",
                    "IsCompletelyDelivered": "b", "IsFinallyInvoiced": "b",
                },
                "nav": {},
            },
        },
    },
    "API_MATERIAL_DOCUMENT_SRV": {
        "descricao": "Documentos de material: entradas de mercadoria (MIGO)",
        "entidades": {
            "A_MaterialDocumentHeader": {
                "chave": ["MaterialDocumentYear", "MaterialDocument"],
                "campos": {
                    "MaterialDocumentYear": "s", "MaterialDocument": "s", "DocumentDate": "d",
                    "PostingDate": "d", "MaterialDocumentHeaderText": "s", "CreatedByUser": "s",
                },
                "nav": {"to_MaterialDocumentItem": ("A_MaterialDocumentItem", ["MaterialDocumentYear", "MaterialDocument"])},
            },
            "A_MaterialDocumentItem": {
                "chave": ["MaterialDocumentYear", "MaterialDocument", "MaterialDocumentItem"],
                "campos": {
                    "MaterialDocumentYear": "s", "MaterialDocument": "s", "MaterialDocumentItem": "s",
                    "Material": "s", "Plant": "s", "GoodsMovementType": "s", "QuantityInEntryUnit": "n",
                    "EntryUnit": "s", "PurchaseOrder": "s", "PurchaseOrderItem": "s", "Supplier": "s",
                    "GdsMvtExtAmtInCoCodeCrcy": "n",
                    "CompanyCodeCurrency": "s",
                },
                "nav": {},
            },
        },
    },
    "API_SUPPLIERINVOICE_PROCESS_SRV": {
        "descricao": "Faturas de fornecedor (MIRO)",
        "entidades": {
            "A_SupplierInvoice": {
                "chave": ["SupplierInvoice", "FiscalYear"],
                "campos": {
                    "SupplierInvoice": "s", "FiscalYear": "s", "CompanyCode": "s", "DocumentDate": "d",
                    "PostingDate": "d", "InvoicingParty": "s", "SupplierInvoiceIDByInvcgParty": "s",
                    "DocumentCurrency": "s", "InvoiceGrossAmount": "n", "PaymentTerms": "s",
                    "DueCalculationBaseDate": "d", "PaymentBlockingReason": "s", "SupplierInvoiceStatus": "s",
                },
                "nav": {"to_SuplrInvcItemPurOrdRef": ("A_SuplrInvcItemPurOrdRef", ["SupplierInvoice", "FiscalYear"])},
            },
            "A_SuplrInvcItemPurOrdRef": {
                "chave": ["SupplierInvoice", "FiscalYear", "SupplierInvoiceItem"],
                "campos": {
                    "SupplierInvoice": "s", "FiscalYear": "s", "SupplierInvoiceItem": "s",
                    "PurchaseOrder": "s", "PurchaseOrderItem": "s", "Plant": "s",
                    "QuantityInPurchaseOrderUnit": "n", "PurchaseOrderQuantityUnit": "s",
                    "SupplierInvoiceItemAmount": "n", "DocumentCurrency": "s",
                    "ReferenceDocument": "s", "ReferenceDocumentFiscalYear": "s",
                },
                "nav": {},
            },
        },
    },
    "API_OPLACCTGDOCITEMCUBE_SRV": {
        "descricao": "Partidas contábeis de fornecedor: em aberto e pagas",
        "entidades": {
            "A_OperationalAcctgDocItemCube": {
                "chave": ["CompanyCode", "FiscalYear", "AccountingDocument", "AccountingDocumentItem"],
                "campos": {
                    "CompanyCode": "s", "FiscalYear": "s", "AccountingDocument": "s",
                    "AccountingDocumentItem": "s", "AccountingDocumentType": "s", "FinancialAccountType": "s",
                    "Supplier": "s", "PostingDate": "d", "DocumentDate": "d", "NetDueDate": "d",
                    "DebitCreditCode": "s", "AmountInCompanyCodeCurrency": "n", "CompanyCodeCurrency": "s",
                    "PaymentTerms": "s", "OriginalReferenceDocument": "s", "DocumentReferenceID": "s",
                    "ClearingAccountingDocument": "s", "ClearingDocFiscalYear": "s", "ClearingDate": "d",
                    "IsReversal": "b", "IsReversed": "b",
                },
                "nav": {},
            },
        },
    },
}


def entidade(servico, nome):
    return SERVICOS[servico]["entidades"][nome]
