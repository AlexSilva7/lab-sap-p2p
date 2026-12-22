"""Aula 4.6: o primeiro teste numa API nova: responde? me deixa entrar? tem dados?

Funciona com a API mock e serve de roteiro para a API da sua empresa:
troque a BASE, a autenticação, o serviço e a entidade.
"""
import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")
SERVICO = "API_PURCHASEORDER_PROCESS_SRV"
ENTIDADE = "A_PurchaseOrder"

SIGNIFICADO = {
    200: "tudo certo",
    401: "não entrou: confira o usuário, a senha ou o token",
    403: "entrou, mas não tem permissão: fale com o time do SAP",
    404: "não achou: confira o endereço, o serviço e a entidade",
}

TESTES = [
    ("Manual", f"{SERVICO}/$metadata", {}),
    ("Um registro", f"{SERVICO}/{ENTIDADE}", {"$top": 1, "$format": "json"}),
    ("Total", f"{SERVICO}/{ENTIDADE}/$count", {}),
]

for nome, caminho, parametros in TESTES:
    resposta = requests.get(f"{BASE}/{caminho}", auth=AUTH, params=parametros, timeout=30)
    status = resposta.status_code
    print(nome.ljust(12), status, SIGNIFICADO.get(status, "veja a mensagem: " + resposta.text[:200]))
