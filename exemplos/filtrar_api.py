"""Aula 5.2: o $filter, para o SAP devolver só as linhas que interessam.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")
URL = f"{BASE}/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice"


def contar(filtro):
    """Quantas faturas atendem ao filtro."""
    resposta = requests.get(f"{URL}/$count", auth=AUTH, params={"$filter": filtro}, timeout=30)
    resposta.raise_for_status()
    return int(resposta.text)


FILTROS = {
    "Da Fornecedora Alfa": "InvoicingParty eq '100045'",
    "Acima de 30 mil": "InvoiceGrossAmount gt 30000M",
    "Bloqueadas": "PaymentBlockingReason ne ''",
    "De março": "PostingDate ge datetime'2026-03-01T00:00:00' and PostingDate lt datetime'2026-04-01T00:00:00'",
    "Da Alfa, em março": "InvoicingParty eq '100045' and PostingDate ge datetime'2026-03-01T00:00:00'"
                         " and PostingDate lt datetime'2026-04-01T00:00:00'",
    "De dois fornecedores": "InvoicingParty eq '100045' or InvoicingParty eq '100004'",
}

for nome, filtro in FILTROS.items():
    print(nome.ljust(22), contar(filtro))
