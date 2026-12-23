"""Aula 8.1: as três fontes do forecast. Quanto já está comprometido?

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import carregar

base, faturas = carregar()

# 1. Já existe a fatura: valor e vencimento conhecidos
abertas = faturas[faturas["Situacao"] == "Em aberto"]

# 2. Chegou, mas a fatura ainda não foi lançada
base["SemFatura"] = (base["QtdRecebida"] - base["QtdFaturada"]) * base["NetPriceAmount"] / base["NetPriceQuantity"]
sem_fatura = base[base["SemFatura"] > 0]

# 3. Foi pedido, mas ainda não chegou
base["AReceber"] = (base["OrderQuantity"] - base["QtdRecebida"]) * base["NetPriceAmount"] / base["NetPriceQuantity"]
a_receber = base[base["AReceber"] > 0]

print(f"Faturas em aberto     {len(abertas):>3}   R$ {abertas['ValorLiquido'].sum():>12,.2f}")
print(f"Recebido sem fatura   {len(sem_fatura):>3}   R$ {sem_fatura['SemFatura'].sum():>12,.2f}")
print(f"Pedido a receber      {len(a_receber):>3}   R$ {a_receber['AReceber'].sum():>12,.2f}")

total = abertas["ValorLiquido"].sum() + sem_fatura["SemFatura"].sum() + a_receber["AReceber"].sum()
print(f"Comprometido                R$ {total:>12,.2f}")
