"""Aula 7.5: pagamos em dia? O pagamento comparado com o vencimento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from pagamentos import carregar

base, faturas = carregar()
pagas = faturas[faturas["Status"] == "Pago"].copy()

# Negativo = antes do vencimento, zero = no dia, positivo = depois
pagas["Dias"] = (pagas["ClearingDate"] - pagas["NetDueDate"]).dt.days

pagas["Prazo"] = "No dia"
pagas.loc[pagas["Dias"] < 0, "Prazo"] = "Antes"
pagas.loc[pagas["Dias"] > 0, "Prazo"] = "Depois"
print(pagas.groupby("Prazo")["Dias"].agg(["count", "mean", "min", "max"]).round(1))

em_dia = (pagas["Dias"] <= 0).mean()
print(f"Pagas em dia: {em_dia:.1%}")

# A média esconde o problema: ela mistura quem adiantou com quem atrasou
print(f"Média geral: {pagas['Dias'].mean():.1f} dia | média das atrasadas: {pagas.loc[pagas['Dias'] > 0, 'Dias'].mean():.1f} dias")
