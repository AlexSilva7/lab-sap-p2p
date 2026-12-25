"""Módulo 9: os controles do fluxo de compras, em um lugar só.

Para usar em outro arquivo desta pasta:

    from controles import carregar_controles, listar_excecoes

    base, faturas, itens = carregar_controles()
    excecoes = listar_excecoes(base, faturas, itens)

Uma exceção não é uma acusação: é uma pergunta que alguém precisa responder.
"""
import pandas as pd

from base_p2p import FATURA, ITEM, conectar, ler_itens_fatura
from pagamentos import carregar

# Ajuste estes limites com a sua empresa. Passou de qualquer um dos dois, vira exceção
LIMITE_PERCENTUAL = 2.0                                  # diferença de preço, em %
LIMITE_VALOR = 50.00                                     # diferença de preço, em reais

# Códigos dos fornecedores que podem cobrar sem pedido (energia, aluguel...). No laboratório, nenhum
SEM_PEDIDO_PERMITIDO = set()

COLUNAS = ["Controle", "Fornecedor", "Fatura", "Ano", "Nota", "Vencimento", "Status", "Bloqueio", "Valor", "Detalhe"]
ORDEM = ["Segurar", "Resolver bloqueio", "Recuperar", "Regularizar"]


def carregar_controles(corte=None):
    """Devolve (base, faturas, itens). itens = uma linha por item de fatura, com o preço do pedido ao lado."""
    base, faturas = carregar(corte)
    itens = ler_itens_fatura(conectar())
    itens = itens.merge(faturas, on=FATURA, validate="many_to_one")       # sem as estornadas
    itens = itens.merge(base[ITEM + ["NetPriceAmount", "NetPriceQuantity"]], on=ITEM, validate="many_to_one")
    preco = itens["NetPriceAmount"] / itens["NetPriceQuantity"]
    itens["Esperado"] = (itens["QuantityInPurchaseOrderUnit"] * preco).round(2)
    itens["Diferenca"] = (itens["SupplierInvoiceItemAmount"] - itens["Esperado"]).round(2)
    return base, faturas, itens


def tres_pontas(base):
    """Pedido x entrada x fatura: uma resposta para cada item de pedido."""
    esperado = base["QtdFaturada"] * base["NetPriceAmount"] / base["NetPriceQuantity"]
    resultado = pd.Series("Bate", index=base.index)
    resultado[(base["ValorFaturado"] - esperado).abs() > 0.05] = "Preço diferente"
    resultado[base["QtdFaturada"] > base["QtdRecebida"]] = "Cobrado a mais"
    resultado[base["QtdFaturada"] == 0] = "Sem fatura"
    return resultado


def preco_divergente(itens, percentual=LIMITE_PERCENTUAL, valor=LIMITE_VALOR):
    """Faturas que cobram mais caro que o pedido, acima do limite aceito."""
    por_fatura = itens.groupby(FATURA, as_index=False).agg(
        PurchaseOrder=("PurchaseOrder", "first"), Esperado=("Esperado", "sum"), Diferenca=("Diferenca", "sum"))
    por_fatura = por_fatura[por_fatura["Diferenca"] > 0].copy()
    por_fatura["Percentual"] = (por_fatura["Diferenca"] / por_fatura["Esperado"] * 100).round(1)
    passou = (por_fatura["Percentual"] > percentual) | (por_fatura["Diferenca"] > valor)
    return por_fatura[passou].sort_values("Diferenca", ascending=False)


def limpar_nota(numero):
    """Deixa só os algarismos, sem zeros à esquerda: NF-001037, 001037 e 1037 viram 1037."""
    return numero.str.replace(r"\D", "", regex=True).str.lstrip("0")


def notas_repetidas(faturas):
    """A mesma nota, do mesmo fornecedor, lançada mais de uma vez. Devolve da segunda em diante."""
    faturas = faturas.sort_values(["PostingDate", "SupplierInvoice"]).copy()
    faturas["NotaLimpa"] = limpar_nota(faturas["SupplierInvoiceIDByInvcgParty"])
    faturas = faturas[faturas["NotaLimpa"] != ""]                         # sem número, não há o que comparar
    chave = ["InvoicingParty", "NotaLimpa"]
    faturas["Primeira"] = faturas.groupby(chave)["SupplierInvoice"].transform("first")
    return faturas[faturas.duplicated(chave)]


def tirar_faturas(itens, faturas):
    """Os itens que não são das faturas informadas. A chave da fatura é o número e o ano."""
    fora = set(faturas["SupplierInvoice"] + faturas["FiscalYear"])
    return itens[~(itens["SupplierInvoice"] + itens["FiscalYear"]).isin(fora)]


def cobrado_a_mais(base, itens):
    """Itens de pedido com quantidade cobrada maior que a recebida. Aponta a última fatura do item."""
    faturado = itens.sort_values(["PostingDate", "SupplierInvoice"]).groupby(ITEM, as_index=False).agg(
        Cobrada=("QuantityInPurchaseOrderUnit", "sum"),
        SupplierInvoice=("SupplierInvoice", "last"), FiscalYear=("FiscalYear", "last"))
    tabela = base.merge(faturado, on=ITEM, validate="one_to_one")
    tabela["Excesso"] = tabela["Cobrada"] - tabela["QtdRecebida"]
    tabela["ValorExcesso"] = (tabela["Excesso"] * tabela["NetPriceAmount"] / tabela["NetPriceQuantity"]).round(2)
    return tabela[tabela["Excesso"] > 0]


def sem_pedido(faturas, permitidos=None):
    """Faturas sem pedido, menos as dos fornecedores autorizados."""
    permitidos = SEM_PEDIDO_PERMITIDO if permitidos is None else permitidos
    return faturas[~faturas["TemPedido"] & ~faturas["InvoicingParty"].isin(permitidos)]


def definir_acao(linha):
    """O que ainda dá para fazer com cada exceção."""
    if linha["Status"] in ("A vencer", "Vencido"):
        return "Resolver bloqueio" if linha["Bloqueio"] else "Segurar"    # o dinheiro ainda não saiu
    return "Regularizar" if linha["Controle"] == "Sem pedido" else "Recuperar"


def listar_excecoes(base, faturas, itens):
    """Todos os controles em uma lista só: uma linha por exceção, com o valor a verificar e a ação."""
    repetidas = notas_repetidas(faturas).assign(Controle="Nota repetida")
    repetidas["Valor"] = repetidas["ValorLiquido"]
    repetidas["Detalhe"] = "Mesma nota da fatura " + repetidas["Primeira"]

    # A nota repetida também estoura a quantidade. Ela já foi contada: sai dos outros controles
    itens = tirar_faturas(itens, repetidas)
    preco = preco_divergente(itens).assign(Controle="Preço diferente")
    preco["Valor"] = preco["Diferenca"]
    preco["Detalhe"] = "Pedido " + preco["PurchaseOrder"] + ": " + preco["Percentual"].astype(str) + "% acima"

    excesso = cobrado_a_mais(base, itens).assign(Controle="Cobrado a mais")
    excesso["Valor"] = excesso["ValorExcesso"]
    excesso["Detalhe"] = "Pedido " + excesso["PurchaseOrder"] + ", item " + excesso["PurchaseOrderItem"]

    avulsas = sem_pedido(faturas).assign(Controle="Sem pedido", Detalhe="Quem aprovou esta compra?")
    avulsas["Valor"] = avulsas["ValorLiquido"]

    partes = [t[["Controle"] + FATURA + ["Valor", "Detalhe"]] for t in (preco, repetidas, excesso, avulsas)]
    lista = pd.concat([t for t in partes if len(t)], ignore_index=True)
    lista = lista.merge(faturas, on=FATURA, validate="many_to_one")
    lista = lista.rename(columns={"SupplierInvoice": "Fatura", "FiscalYear": "Ano", "SupplierInvoiceIDByInvcgParty": "Nota",
                                  "NetDueDate": "Vencimento", "PaymentBlockingReason": "Bloqueio"})[COLUNAS]

    lista["Acao"] = pd.Categorical(lista.apply(definir_acao, axis=1), categories=ORDEM, ordered=True)
    return lista.sort_values(["Acao", "Valor"], ascending=[True, False], ignore_index=True)
