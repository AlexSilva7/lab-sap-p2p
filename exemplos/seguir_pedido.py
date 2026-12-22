"""Aula 3.6: seguir um pedido pelas chaves, da requisição ao pagamento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
Troque o número em PEDIDO para seguir outra compra.
"""
from datetime import datetime, timezone

import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")

PEDIDO = "4500001234"


def buscar(servico, entidade, filtro):
    """Busca na API só as linhas que atendem ao filtro (o $filter é assunto do módulo 5)."""
    resposta = requests.get(
        f"{BASE}/{servico}/{entidade}",
        auth=AUTH,
        params={"$filter": filtro, "$format": "json"},
    )
    resposta.raise_for_status()
    return resposta.json()["d"]["results"]


def data(texto):
    """Converte a data do SAP, /Date(1772668800000)/, para 05/03/2026."""
    if not texto:
        return "-"
    milissegundos = int(texto[6:-2])
    return datetime.fromtimestamp(milissegundos / 1000, tz=timezone.utc).strftime("%d/%m/%Y")


# 1. Pedido: cabeçalho e itens
pedido = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", f"PurchaseOrder eq '{PEDIDO}'")[0]
itens = buscar("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrderItem", f"PurchaseOrder eq '{PEDIDO}'")

# 2. Requisição: o item do pedido guarda o número e o item dela
for item in itens:
    requisicao, item_req = item["PurchaseRequisition"], item["PurchaseRequisitionItem"]
    if not requisicao:
        print("Requisição    (pedido criado direto)")
        continue
    linha = buscar("API_PURCHASEREQ_PROCESS_SRV", "A_PurchaseRequisitionItem",
                   f"PurchaseRequisition eq '{requisicao}' and PurchaseRequisitionItem eq '{item_req}'")[0]
    print("Requisição   ", requisicao, data(linha["CreationDate"]))

print("Pedido       ", PEDIDO, data(pedido["PurchaseOrderDate"]))

# 3. Entradas: apontam para o pedido
entradas = buscar("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentItem", f"PurchaseOrder eq '{PEDIDO}'")
for entrada in entradas:
    documento = entrada["MaterialDocument"]
    cabecalho = buscar("API_MATERIAL_DOCUMENT_SRV", "A_MaterialDocumentHeader", f"MaterialDocument eq '{documento}'")[0]
    print("Entrada      ", documento, data(cabecalho["PostingDate"]), "| quantidade:", entrada["QuantityInEntryUnit"])

# 4. Faturas: os itens também apontam para o pedido. O set tira as repetidas.
itens_fatura = buscar("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SuplrInvcItemPurOrdRef", f"PurchaseOrder eq '{PEDIDO}'")
faturas = sorted({(i["SupplierInvoice"], i["FiscalYear"]) for i in itens_fatura})

for numero, ano in faturas:
    fatura = buscar("API_SUPPLIERINVOICE_PROCESS_SRV", "A_SupplierInvoice",
                    f"SupplierInvoice eq '{numero}' and FiscalYear eq '{ano}'")[0]
    print("Fatura       ", numero, data(fatura["PostingDate"]), "| valor:", fatura["InvoiceGrossAmount"])

    # 5. Contabilidade: a chave é o número da fatura + o ano (o AWKEY)
    chave = numero + ano
    contabil = buscar("API_OPLACCTGDOCITEMCUBE_SRV", "A_OperationalAcctgDocItemCube",
                      f"OriginalReferenceDocument eq '{chave}'")[0]
    print("Contabilidade", contabil["AccountingDocument"], "vence em", data(contabil["NetDueDate"]))

    # 6. Pagamento: o documento de compensação (o AUGBL)
    pagamento = contabil["ClearingAccountingDocument"]
    if pagamento:
        print("Pagamento    ", pagamento, data(contabil["ClearingDate"]))
    else:
        print("Pagamento     em aberto")
