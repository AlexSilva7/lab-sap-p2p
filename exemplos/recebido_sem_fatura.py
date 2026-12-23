"""Aula 8.3: o que chegou e ainda não tem fatura. Estimar a data do pagamento.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
"""
from forecast import LIMITE_SEM_FATURA, estimar_prazos, recebido_sem_fatura
from pagamentos import carregar

base, faturas = carregar()
prazos = estimar_prazos(base, faturas)
print(f"Da entrada até a fatura: {prazos['fatura']:.0f} dias")

recebido = recebido_sem_fatura(base, prazos)
recebido["Antigo"] = recebido["DiasSemFatura"] > LIMITE_SEM_FATURA
print(recebido.groupby("Antigo")["Valor"].agg(["count", "sum"]))

recente = recebido[~recebido["Antigo"]].sort_values("Vencimento")
print(recente[["Fornecedor", "Documento", "DiasSemFatura", "Vencimento", "Valor"]].head().to_string(index=False))
