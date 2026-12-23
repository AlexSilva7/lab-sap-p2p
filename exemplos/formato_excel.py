"""A função formatar da aula 7.7, em um arquivo próprio: serve para qualquer relatório em Excel.

    from formato_excel import formatar
"""
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REAIS = "#,##0.00"                                       # o Excel em português mostra 1.234,56
DATA = "dd/mm/yyyy"
AZUL = PatternFill("solid", fgColor="1F3864")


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
        aba.column_dimensions[get_column_letter(coluna[0].column)].width = min(max(maior + 4, 14), 45)
