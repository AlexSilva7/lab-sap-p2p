"""Aula 5.8: um cliente reutilizável para as APIs OData V2 do SAP.

Reúne o que vimos no módulo 5: opções do OData, páginas, novas tentativas e tipos.
Para usar em outro arquivo desta pasta:

    from cliente_sap import ClienteSAP

    sap = ClienteSAP("http://localhost:8000/sap/opu/odata/sap", "aluno", "sap123")
    df = sap.tabela("API_PURCHASEORDER_PROCESS_SRV", "A_PurchaseOrder", top=5)
"""
import time

import pandas as pd
import requests

TEMPORARIOS = {429, 500, 502, 503, 504}      # erros que podem passar sozinhos


class ClienteSAP:
    def __init__(self, base, usuario, senha):
        self.base = base
        self.sessao = requests.Session()      # guarda o acesso para todas as chamadas
        self.sessao.auth = (usuario, senha)
        # Com token (OAuth 2.0), troque a linha de cima por:
        # self.sessao.headers["Authorization"] = f"Bearer {token}"

    def buscar(self, servico, entidade, **opcoes):
        """Todos os registros, como lista de dicionários. As opções vão sem o $: filter=..., select=..."""
        parametros = {"$format": "json"}
        for nome, valor in opcoes.items():
            parametros["$" + nome] = valor

        url = f"{self.base}/{servico}/{entidade}"
        registros = []
        while url:
            d = self._chamar(url, parametros).json()["d"]
            registros.extend(d["results"])
            url = d.get("__next")
            parametros = None                 # o link da próxima página já traz os parâmetros
        return registros

    def tabela(self, servico, entidade, numeros=(), **opcoes):
        """O mesmo que buscar, mas devolve um DataFrame com datas e números convertidos.

        numeros: as colunas de valor e quantidade. Códigos, como pedido e fornecedor, ficam como texto.
        """
        df = pd.DataFrame(self.buscar(servico, entidade, **opcoes))
        for coluna in df.columns:
            exemplo = df[coluna].dropna()
            if exemplo.empty:
                continue
            exemplo = exemplo.iloc[0]
            if isinstance(exemplo, dict):                                   # __metadata e atalhos do OData
                df = df.drop(columns=coluna)
            elif isinstance(exemplo, str) and exemplo.startswith("/Date("):
                milissegundos = df[coluna].str.extract(r"(-?\d+)")[0]
                df[coluna] = pd.to_datetime(pd.to_numeric(milissegundos), unit="ms")
        for coluna in numeros:
            if coluna in df.columns:
                df[coluna] = pd.to_numeric(df[coluna])
        return df

    def _chamar(self, url, parametros, tentativas=4):
        """Uma chamada, com novas tentativas quando o erro é passageiro."""
        for tentativa in range(1, tentativas + 1):
            try:
                resposta = self.sessao.get(url, params=parametros, timeout=30)
            except (requests.ConnectionError, requests.Timeout):
                motivo = "sem resposta"
            else:
                if resposta.ok:
                    return resposta
                motivo = f"erro {resposta.status_code}: {self._mensagem(resposta)}"
                if resposta.status_code not in TEMPORARIOS:
                    raise RuntimeError(motivo)
            if tentativa < tentativas:
                time.sleep(2 ** (tentativa - 1))      # 1, 2, 4 segundos
        raise RuntimeError(f"Desisti depois de {tentativas} tentativas: {motivo}")

    @staticmethod
    def _mensagem(resposta):
        try:
            return resposta.json()["error"]["message"]["value"]
        except (ValueError, KeyError, TypeError):
            return resposta.text[:200]
