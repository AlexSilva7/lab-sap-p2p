"""Sobe a API mock: python -m mock_s4

Opções para treinar (módulos 5 e 6):
  --pagina 200   devolve no máximo 200 registros por resposta, com o link __next
  --falhas       a cada 3 chamadas, a primeira devolve o erro 503
  --casos        inclui 5 pedidos com estorno, devolução, imposto retido e adiantamento
"""
import argparse
import os

import uvicorn

from .dados import tabelas

if __name__ == "__main__":
    opcoes = argparse.ArgumentParser(prog="python -m mock_s4", description="API mock do S/4HANA")
    opcoes.add_argument("--pagina", type=int, metavar="N", help="máximo de registros por resposta (padrão: 1000)")
    opcoes.add_argument("--falhas", action="store_true", help="a cada 3 chamadas, a primeira devolve o erro 503")
    opcoes.add_argument("--casos", action="store_true",
                        help="inclui 5 pedidos com estorno, devolução, imposto retido e adiantamento")
    args = opcoes.parse_args()
    if args.pagina is not None:
        if args.pagina < 1:
            opcoes.error("--pagina precisa ser 1 ou mais")
        os.environ["MOCK_PAGINA"] = str(args.pagina)
    if args.falhas:
        os.environ["MOCK_FALHAS"] = "1"

    if args.casos:
        os.environ["MOCK_CASOS"] = "1"

    porta = int(os.environ.get("MOCK_PORTA", "8000"))
    tabelas()  # gera a base antes de abrir a porta
    print(f"API mock do S/4HANA no ar em http://localhost:{porta}  (Ctrl+C para parar)")
    uvicorn.run("mock_s4.app:app", host="127.0.0.1", port=porta, log_level="warning")
