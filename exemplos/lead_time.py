"""Aula 7.6: o lead time, quanto tempo leva do pedido ao pagamento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import carregar

base, faturas = carregar()

# 1. Só os itens que terminaram: tudo recebido, tudo cobrado e nada em aberto
completo = (
    (base["QtdRecebida"] >= base["OrderQuantity"])
    & (base["QtdFaturada"] >= base["OrderQuantity"])
    & (base["ValorAberto"] == 0)
    & base["UltimoPagamento"].notna()
)
itens = base[completo].copy()
print("Itens completos:", len(itens), "de", len(base))

# 2. Os dias de cada etapa
itens["Entrega"] = (itens["UltimaEntrada"] - itens["PurchaseOrderDate"]).dt.days
itens["Fatura"] = (itens["UltimaFatura"] - itens["UltimaEntrada"]).dt.days
itens["Pagamento"] = (itens["UltimoPagamento"] - itens["UltimaFatura"]).dt.days
itens["Total"] = (itens["UltimoPagamento"] - itens["PurchaseOrderDate"]).dt.days

etapas = ["Entrega", "Fatura", "Pagamento", "Total"]
print(itens[etapas].agg(["mean", "median", "max"]).round(1))

# 3. Desafio: os fornecedores que mais demoram para entregar (com pelo menos 10 itens)
entrega = itens.groupby("SupplierName")["Entrega"].agg(["count", "median"])
print(entrega[entrega["count"] >= 10].sort_values("median", ascending=False).head(3))
