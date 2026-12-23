"""Módulo 7: as regras do relatório de pagamentos, em um lugar só.

Para usar em outro arquivo desta pasta:

    from pagamentos import carregar

    base, faturas = carregar()

A tabela faturas vem com três colunas a mais: Fornecedor, Status e DiasAtraso.
"""
import pandas as pd

from base_p2p import conectar, conferir, montar_base

# A data de corte do laboratório. Na sua empresa: HOJE = pd.Timestamp.today().normalize()
HOJE = pd.Timestamp("2026-11-30")

# As faixas do aging: cada faixa vai do limite anterior (sem incluir) até o seu limite (incluindo)
LIMITES = [0, 30, 60, 90, 180, float("inf")]
FAIXAS = ["1 a 30", "31 a 60", "61 a 90", "91 a 180", "mais de 180"]


def classificar(faturas, hoje=HOJE):
    """Separa o que está em aberto em A vencer e Vencido, e conta os dias de atraso."""
    faturas = faturas[faturas["Situacao"] != "Estornada"].copy()
    aberta = faturas["Situacao"] == "Em aberto"
    atrasada = faturas["NetDueDate"] < hoje                # quem vence hoje ainda está no prazo

    faturas["Status"] = faturas["Situacao"]
    faturas.loc[aberta, "Status"] = "A vencer"
    faturas.loc[aberta & atrasada, "Status"] = "Vencido"

    dias = (hoje - faturas["NetDueDate"]).dt.days
    faturas["DiasAtraso"] = dias.where(faturas["Status"] == "Vencido", 0)
    return faturas


def por_fornecedor(faturas):
    """Uma linha por fornecedor, uma coluna por status."""
    tabela = faturas.pivot_table(index="Fornecedor", columns="Status", values="ValorLiquido", aggfunc="sum", fill_value=0)
    tabela["Em aberto"] = tabela["A vencer"] + tabela["Vencido"]
    return tabela.sort_values("Vencido", ascending=False).round(2)


def aging(faturas):
    """Só o que está vencido: uma linha por fornecedor, uma coluna por faixa de atraso."""
    vencidas = faturas[faturas["Status"] == "Vencido"].copy()
    vencidas["Faixa"] = pd.cut(vencidas["DiasAtraso"], bins=LIMITES, labels=FAIXAS)
    tabela = vencidas.pivot_table(index="Fornecedor", columns="Faixa", values="ValorLiquido",
                                  aggfunc="sum", fill_value=0, observed=False)
    tabela["Total"] = tabela.sum(axis=1)
    return tabela.sort_values("Total", ascending=False).round(2)


def carregar(corte=None):
    """Monta a base, confere os totais e devolve (base, faturas), com as faturas já classificadas.

    corte: para ver a situação em uma data do passado (aula 8.6).
    """
    sap = conectar()
    base, faturas = montar_base(sap, corte)
    conferir(base, faturas)

    nomes = sap.tabela("API_BUSINESS_PARTNER", "A_Supplier", select="Supplier,SupplierName")
    nomes.columns = ["InvoicingParty", "Fornecedor"]
    faturas = faturas.merge(nomes, on="InvoicingParty", how="left", validate="many_to_one")
    return base, classificar(faturas, HOJE if corte is None else corte)
