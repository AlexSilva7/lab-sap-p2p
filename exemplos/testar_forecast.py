"""Aula 8.6: o forecast acerta? Voltar no tempo e comparar o previsto com o que foi pago.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
import pandas as pd

from forecast import por_semana, projetar
from pagamentos import carregar

pagas = carregar()[1].query("Status == 'Pago'")


def comparar(corte):
    """O forecast feito na data de corte, ao lado do que saiu do caixa depois dela."""
    base, faturas = carregar(corte)                      # só o que já existia naquela data
    previsto, _ = projetar(base, faturas, hoje=corte)
    tabela = por_semana(previsto, hoje=corte)[["Total"]].rename(columns={"Total": "Previsto"})

    depois = pagas[pagas["ClearingDate"] >= corte]
    segunda = depois["ClearingDate"] - pd.to_timedelta(depois["ClearingDate"].dt.day_of_week, unit="D")
    realizado = depois.groupby(segunda)["ValorLiquido"].sum()
    tabela["Realizado"] = realizado.reindex(tabela.index).fillna(0)
    return tabela


print(comparar(pd.Timestamp("2026-09-28")))

# Um teste só pode ser sorte. Repita com outras datas
print()
for corte in pd.to_datetime(["2026-06-29", "2026-07-27", "2026-08-31", "2026-09-28"]):
    tabela = comparar(corte)
    perto, tudo = tabela.head(4).sum(), tabela.sum()
    print(f"{corte:%d/%m/%Y}   4 semanas: {perto['Previsto'] / perto['Realizado']:.0%}"
          f"   8 semanas: {tudo['Previsto'] / tudo['Realizado']:.0%}")
