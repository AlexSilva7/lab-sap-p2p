"""Aula 7.7: o relatório de pagamentos completo, em um Excel formatado.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from pagamentos import HOJE, aging, carregar, por_fornecedor

ARQUIVO = "relatorio_pagamentos.xlsx"
REAIS = "#,##0.00"                                       # o Excel em português mostra 1.234,56
DATA = "dd/mm/yyyy"
AZUL = PatternFill("solid", fgColor="1F3864")
VERMELHO = PatternFill("solid", fgColor="F8CBAD")


def formatar(aba):
    """Cabeçalho, filtro, largura das colunas e formato de valores e datas."""
    aba.freeze_panes = "B2"                              # a primeira linha e a primeira coluna ficam paradas
    aba.auto_filter.ref = aba.dimensions
    for celula in aba[1]:
        celula.fill = AZUL
        celula.font = Font(bold=True, color="FFFFFF")
        celula.alignment = Alignment(horizontal="center")

    for coluna in aba.columns:
        for celula in coluna[1:]:
            if isinstance(celula.value, float):
                celula.number_format = REAIS
            elif hasattr(celula.value, "year"):
                celula.number_format = DATA
        maior = max(len(str(celula.value or "")) for celula in coluna)
        aba.column_dimensions[get_column_letter(coluna[0].column)].width = min(max(maior + 4, 14), 40)


def destacar_vencidos(aba):
    """Pinta de vermelho claro as linhas com status Vencido."""
    for linha in aba.iter_rows(min_row=2):
        if any(celula.value == "Vencido" for celula in linha):
            for celula in linha:
                celula.fill = VERMELHO


base, faturas = carregar()

resumo = faturas.groupby("Status")["ValorLiquido"].agg(["count", "sum"]).reset_index()
resumo.columns = ["Status", "Faturas", "Valor"]

abertas = faturas[faturas["Situacao"] == "Em aberto"].sort_values("NetDueDate")
abertas = abertas[["Fornecedor", "SupplierInvoice", "SupplierInvoiceIDByInvcgParty", "NetDueDate",
                   "ValorLiquido", "Status", "DiasAtraso", "PaymentBlockingReason"]]
abertas.columns = ["Fornecedor", "Fatura", "Nota fiscal", "Vencimento", "Valor", "Status", "Dias de atraso", "Bloqueio"]

with pd.ExcelWriter(ARQUIVO, engine="openpyxl") as arquivo:
    resumo.to_excel(arquivo, sheet_name="Resumo", index=False)
    por_fornecedor(faturas).reset_index().to_excel(arquivo, sheet_name="Por fornecedor", index=False)
    aging(faturas).reset_index().to_excel(arquivo, sheet_name="Aging", index=False)
    abertas.to_excel(arquivo, sheet_name="Em aberto", index=False)

    for aba in arquivo.sheets.values():
        formatar(aba)
    destacar_vencidos(arquivo.sheets["Em aberto"])

# O total de cada aba tem que contar a mesma história
vencido = faturas.loc[faturas["Status"] == "Vencido", "ValorLiquido"].sum()
assert abs(aging(faturas)["Total"].sum() - vencido) < 1, "O aging não fecha com o total vencido"
assert abs(abertas["Valor"].sum() - por_fornecedor(faturas)["Em aberto"].sum()) < 1, "O total em aberto não fecha"

print(f"Data de corte: {HOJE:%d/%m/%Y}")
print(resumo.to_string(index=False))
print(f"Gerado: {ARQUIVO}")
