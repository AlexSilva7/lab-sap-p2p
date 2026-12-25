"""Aula 9.7: o relatório de exceções em Excel, com o que é novo e o que já foi comentado.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).

    python exemplos/relatorio_excecoes.py 2026-11-23      a lista como ela estava em 23/11
    python exemplos/relatorio_excecoes.py                 a lista de hoje, comparada com a anterior
"""
import sys
from pathlib import Path

import pandas as pd

from controles import LIMITE_PERCENTUAL, LIMITE_VALOR, carregar_controles, listar_excecoes
from formato_excel import formatar
from pagamentos import HOJE

CHAVE = ["Controle", "Fatura", "Ano", "Detalhe"]          # o que identifica uma exceção de uma semana para a outra

data = pd.Timestamp(sys.argv[1]) if len(sys.argv) > 1 else HOJE
arquivo = Path(f"excecoes_{data:%Y-%m-%d}.xlsx")
if arquivo.exists():                                      # não apaga o que a equipe já escreveu neste arquivo
    sys.exit(f"{arquivo} já existe. Apague ou renomeie antes de gerar de novo.")

excecoes = listar_excecoes(*carregar_controles(None if data == HOJE else data))
excecoes["Acao"] = excecoes["Acao"].astype(str)
excecoes = excecoes.rename(columns={"Acao": "Ação"})        # no Excel, com acento

# O último relatório antes deste: a data no nome do arquivo resolve a ordem
anteriores = sorted(a for a in Path(".").glob("excecoes_????-??-??.xlsx") if a.name < arquivo.name)
if anteriores:
    antes = pd.read_excel(anteriores[-1], sheet_name="Exceções", dtype={"Fatura": str, "Ano": str})
    excecoes = excecoes.merge(antes[CHAVE + ["Comentário"]], on=CHAVE, how="left", validate="one_to_one", indicator=True)
    excecoes["Nova"] = excecoes.pop("_merge").map({"left_only": "Sim", "both": "Não"}).astype(str)
    print(f"Comparado com {anteriores[-1]}")
else:
    excecoes["Comentário"] = None
    excecoes["Nova"] = "Sim"

resumo = excecoes.groupby(["Ação", "Controle"], as_index=False).agg(Excecoes=("Valor", "count"), Valor=("Valor", "sum"))
resumo = resumo.rename(columns={"Excecoes": "Exceções"})
regras = pd.DataFrame([
    ("Data de corte", f"{data:%d/%m/%Y}"),
    ("Limite de preço, em %", LIMITE_PERCENTUAL),
    ("Limite de preço, em R$", LIMITE_VALOR),
], columns=["Regra", "Valor"])

with pd.ExcelWriter(arquivo, engine="openpyxl") as saida:
    excecoes.to_excel(saida, sheet_name="Exceções", index=False)
    resumo.to_excel(saida, sheet_name="Resumo", index=False)
    regras.to_excel(saida, sheet_name="Regras", index=False)
    for aba in saida.sheets.values():
        formatar(aba)

print(f"Exceções: {len(excecoes)} | Novas: {(excecoes['Nova'] == 'Sim').sum()}")
print(f"Gerado: {arquivo}")
