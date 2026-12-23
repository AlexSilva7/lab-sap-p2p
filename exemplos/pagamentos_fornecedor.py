"""Aula 7.2: pago, a vencer e vencido por fornecedor.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import carregar

base, faturas = carregar()

# 1. A tabela dinâmica: uma linha por fornecedor, uma coluna por status
tabela = faturas.pivot_table(index="Fornecedor", columns="Status", values="ValorLiquido", aggfunc="sum", fill_value=0)
tabela["Em aberto"] = tabela["A vencer"] + tabela["Vencido"]
print("Fornecedores:", len(tabela), "| com algo vencido:", (tabela["Vencido"] > 0).sum())

# 2. Os 5 com mais valor vencido
print(tabela.sort_values("Vencido", ascending=False).head().round(2).to_string())

# 3. Quanto os 5 maiores representam do total vencido
maiores = tabela["Vencido"].nlargest(5).sum()
print(f"Os 5 maiores: {maiores / tabela['Vencido'].sum():.0%} do vencido")
