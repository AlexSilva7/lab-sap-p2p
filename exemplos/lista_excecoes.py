"""Aula 9.6: todos os controles em uma lista só, com a ação para cada exceção.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from controles import carregar_controles, listar_excecoes

excecoes = listar_excecoes(*carregar_controles())

print(excecoes.groupby("Controle")["Valor"].agg(["count", "sum"]))
print(excecoes.groupby("Acao", observed=False)["Valor"].agg(["count", "sum"]))

# O que ainda dá para evitar vem primeiro
print(excecoes[["Acao", "Controle", "Fornecedor", "Fatura", "Vencimento", "Valor"]].head(5).to_string(index=False))
