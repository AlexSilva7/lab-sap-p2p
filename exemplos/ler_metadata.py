"""Aula 4.2: ler o $metadata, o manual que vem dentro de cada serviço OData.

Precisa da API mock no ar (python -m mock_s4, em outro terminal).
Troque o nome em SERVICO para conhecer outra API.
"""
import xml.etree.ElementTree as ET

import requests

BASE = "http://localhost:8000/sap/opu/odata/sap"
AUTH = ("aluno", "sap123")

SERVICO = "API_PURCHASEORDER_PROCESS_SRV"

resposta = requests.get(f"{BASE}/{SERVICO}/$metadata", auth=AUTH)
resposta.raise_for_status()

# O $metadata vem em XML. O {*} ignora o prefixo que o XML põe antes de cada nome.
documento = ET.fromstring(resposta.content)

for tipo in documento.iterfind(".//{*}EntityType"):
    chaves = [c.get("Name") for c in tipo.iterfind("{*}Key/{*}PropertyRef")]
    campos = tipo.findall("{*}Property")
    navegacoes = [n.get("Name") for n in tipo.iterfind("{*}NavigationProperty")]

    print()
    print(tipo.get("Name"), "|", len(campos), "campos")
    print("  chave:", ", ".join(chaves))
    if navegacoes:
        print("  navega para:", ", ".join(navegacoes))
    for campo in campos:
        print("   ", campo.get("Name").ljust(28), campo.get("Type"))
