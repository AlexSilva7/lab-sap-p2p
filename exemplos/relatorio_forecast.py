"""Aula 8.7: o forecast de desembolso completo, em um Excel formatado.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from forecast import por_mes, por_semana, projetar
from formato_excel import formatar
from pagamentos import HOJE, carregar

ARQUIVO = f"forecast_{HOJE:%Y-%m-%d}.xlsx"               # a data no nome guarda o histórico

base, faturas = carregar()
previsto, pendencias = projetar(base, faturas)

semanal = por_semana(previsto)
semanal["Acumulado"] = semanal["Total"].cumsum().round(2)
mensal = por_mes(previsto)
mensal.index = mensal.index.strftime("%m/%Y")

# Nada pode sumir no caminho: previsto + pendências = tudo o que já está comprometido
preco = base["NetPriceAmount"] / base["NetPriceQuantity"]
comprometido = (
    faturas.loc[faturas["Situacao"] == "Em aberto", "ValorLiquido"].sum()
    + ((base["QtdRecebida"] - base["QtdFaturada"]).clip(lower=0) * preco).sum()
    + ((base["OrderQuantity"] - base["QtdRecebida"]).clip(lower=0) * preco).sum()
)
total = previsto["Valor"].sum() + pendencias["Valor"].sum()
assert abs(total - comprometido) < 1, "O forecast não fecha com o comprometido"

with pd.ExcelWriter(ARQUIVO, engine="openpyxl") as arquivo:
    semanal.reset_index().to_excel(arquivo, sheet_name="Por semana", index=False)
    mensal.reset_index().to_excel(arquivo, sheet_name="Por mês", index=False)
    previsto.sort_values("Pagamento").to_excel(arquivo, sheet_name="Detalhe", index=False)
    pendencias.sort_values("Valor", ascending=False).to_excel(arquivo, sheet_name="Pendências", index=False)
    for aba in arquivo.sheets.values():
        formatar(aba)

print(f"Próximas 8 semanas    R$ {semanal['Total'].sum():>12,.2f}")
print(f"Depois disso          R$ {previsto['Valor'].sum() - semanal['Total'].sum():>12,.2f}")
print(f"Pendências            R$ {pendencias['Valor'].sum():>12,.2f}")
print(f"Comprometido          R$ {comprometido:>12,.2f}")
print(f"Gerado: {ARQUIVO}")
