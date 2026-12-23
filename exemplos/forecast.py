"""Módulo 8: o forecast de desembolso, em um lugar só.

Para usar em outro arquivo desta pasta:

    from forecast import projetar, por_semana
    from pagamentos import carregar

    base, faturas = carregar()
    previsto, pendencias = projetar(base, faturas)

    previsto     o que tem data para sair do caixa: Origem, Fornecedor, Documento, Valor, Vencimento, Pagamento
    pendencias   o que devemos, mas sem data confiável: vencido, bloqueado, recebido há muito tempo sem fatura
"""
import pandas as pd

from pagamentos import HOJE

ORIGENS = ["Fatura a vencer", "Recebido sem fatura", "Pedido a receber"]      # da mais certa para a menos certa
COLUNAS = ["Origem", "Fornecedor", "Documento", "Valor", "Vencimento"]

# Ajuste para a sua empresa
DIAS_DE_PAGAMENTO = {1, 4}                               # 0 = segunda, 1 = terça, ..., 4 = sexta
FERIADOS = {pd.Timestamp("2026-12-25"), pd.Timestamp("2027-01-01")}
LIMITE_SEM_FATURA = 30                                   # dias: depois disso, a entrada vira pendência


def dias(intervalo):
    """Transforma um número de dias em intervalo de tempo, para somar em uma data."""
    return pd.to_timedelta(intervalo, unit="D")


def estimar_prazos(base, faturas):
    """O que o histórico ensina: dias de entrega, dias até a fatura e o prazo de cada fornecedor."""
    completo = base[(base["QtdRecebida"] >= base["OrderQuantity"]) & (base["QtdFaturada"] >= base["OrderQuantity"])
                    & (base["ValorAberto"] == 0) & base["UltimoPagamento"].notna()]       # o mesmo filtro da aula 7.6
    prazo = (faturas["NetDueDate"] - faturas["PostingDate"]).dt.days
    return {
        "entrega": (completo["UltimaEntrada"] - completo["PurchaseOrderDate"]).dt.days.median(),
        "fatura": (completo["UltimaFatura"] - completo["UltimaEntrada"]).dt.days.median(),
        "prazo": prazo.groupby(faturas["InvoicingParty"]).median(),
        "prazo_geral": prazo.median(),
    }


def vencimento_estimado(data_fatura, fornecedor, prazos):
    """A data da fatura mais o prazo do fornecedor. Fornecedor sem histórico usa o prazo geral."""
    return data_fatura + dias(fornecedor.map(prazos["prazo"]).fillna(prazos["prazo_geral"]))


def faturas_a_vencer(faturas):
    """Fonte 1: a fatura já existe. Valor e vencimento são conhecidos."""
    tabela = faturas[faturas["Status"] == "A vencer"].rename(
        columns={"SupplierInvoice": "Documento", "ValorLiquido": "Valor", "NetDueDate": "Vencimento"})
    tabela["Origem"] = "Fatura a vencer"
    return tabela[COLUNAS + ["PaymentBlockingReason"]]


def recebido_sem_fatura(base, prazos, hoje=HOJE):
    """Fonte 2: o material chegou, a fatura não. O valor é conhecido, a data é estimada."""
    tabela = base.copy()
    preco = tabela["NetPriceAmount"] / tabela["NetPriceQuantity"]
    tabela["Valor"] = ((tabela["QtdRecebida"] - tabela["QtdFaturada"]) * preco).round(2)
    tabela = tabela[tabela["Valor"] > 0].copy()

    fatura = tabela["UltimaEntrada"] + dias(prazos["fatura"])
    fatura = fatura.clip(lower=hoje)                     # se já devia ter chegado, conta a partir de hoje
    tabela["Vencimento"] = vencimento_estimado(fatura, tabela["Supplier"], prazos)
    tabela["DiasSemFatura"] = (hoje - tabela["UltimaEntrada"]).dt.days
    tabela["Origem"] = "Recebido sem fatura"
    tabela = tabela.rename(columns={"SupplierName": "Fornecedor", "PurchaseOrder": "Documento"})
    return tabela[COLUNAS + ["DiasSemFatura"]]


def pedidos_a_receber(base, prazos, hoje=HOJE):
    """Fonte 3: o pedido foi feito, o material não chegou. Entrega e fatura são estimadas.

    Na sua empresa, tire antes os itens com IsCompletelyDelivered (entrega concluída) ou PurchasingDocumentDeletionCode
    (item eliminado): deles, não chega mais nada.
    """
    tabela = base.copy()
    preco = tabela["NetPriceAmount"] / tabela["NetPriceQuantity"]
    tabela["Valor"] = ((tabela["OrderQuantity"] - tabela["QtdRecebida"]) * preco).round(2)
    tabela = tabela[tabela["Valor"] > 0].copy()

    entrega = tabela["PurchaseOrderDate"] + dias(prazos["entrega"])
    entrega = entrega.clip(lower=hoje)                   # entrega atrasada: conta a partir de hoje
    tabela["Vencimento"] = vencimento_estimado(entrega + dias(prazos["fatura"]), tabela["Supplier"], prazos)
    tabela["Origem"] = "Pedido a receber"
    tabela = tabela.rename(columns={"SupplierName": "Fornecedor", "PurchaseOrder": "Documento"})
    return tabela[COLUNAS]


def dia_de_pagamento(vencimento, hoje=HOJE):
    """O último dia de pagamento até o vencimento. Se ele já passou, o próximo a partir de hoje."""
    def paga(dia):
        return dia.weekday() in DIAS_DE_PAGAMENTO and dia not in FERIADOS

    dia = vencimento
    while not paga(dia):
        dia -= pd.Timedelta(days=1)
    if dia < hoje:
        dia = hoje
        while not paga(dia):
            dia += pd.Timedelta(days=1)
    return dia


def projetar(base, faturas, hoje=HOJE):
    """Junta as três fontes e separa o que tem data (previsto) do que precisa de solução (pendencias)."""
    prazos = estimar_prazos(base, faturas)
    a_vencer = faturas_a_vencer(faturas)
    recebido = recebido_sem_fatura(base, prazos, hoje)

    bloqueada = a_vencer["PaymentBlockingReason"] != ""
    antigo = recebido["DiasSemFatura"] > LIMITE_SEM_FATURA
    previsto = pd.concat([a_vencer[~bloqueada], recebido[~antigo], pedidos_a_receber(base, prazos, hoje)])
    previsto = previsto[COLUNAS].reset_index(drop=True)
    previsto["Pagamento"] = previsto["Vencimento"].map(lambda dia: dia_de_pagamento(dia, hoje))

    vencidas = faturas[faturas["Status"] == "Vencido"].rename(
        columns={"SupplierInvoice": "Documento", "ValorLiquido": "Valor", "NetDueDate": "Vencimento"})
    pendencias = pd.concat([
        vencidas.assign(Motivo="Fatura vencida"),
        a_vencer[bloqueada].assign(Motivo="Fatura a vencer, bloqueada"),
        recebido[antigo].assign(Motivo=f"Recebido há mais de {LIMITE_SEM_FATURA} dias, sem fatura", Vencimento=pd.NaT),
    ])
    return previsto, pendencias[["Motivo", "Fornecedor", "Documento", "Valor", "Vencimento"]].reset_index(drop=True)


def por_semana(previsto, hoje=HOJE, semanas=8):
    """Uma linha por semana (a data é a segunda-feira), uma coluna por origem. Semana sem pagamento aparece com zero."""
    inicio = hoje - pd.Timedelta(days=hoje.weekday())
    calendario = pd.date_range(inicio, periods=semanas, freq="7D", name="Semana")
    semana = previsto["Pagamento"] - dias(previsto["Pagamento"].dt.day_of_week)
    tabela = previsto.assign(Semana=semana).pivot_table(index="Semana", columns="Origem", values="Valor", aggfunc="sum")
    tabela = tabela.reindex(index=calendario, columns=ORIGENS).fillna(0)
    tabela["Total"] = tabela.sum(axis=1)
    return tabela.round(2)


def por_mes(previsto):
    """Uma linha por mês, uma coluna por origem."""
    mes = previsto["Pagamento"].dt.to_period("M").rename("Mês")
    tabela = previsto.pivot_table(index=mes, columns="Origem", values="Valor", aggfunc="sum", fill_value=0)
    tabela = tabela.reindex(columns=ORIGENS, fill_value=0)
    tabela["Total"] = tabela.sum(axis=1)
    return tabela.round(2)
