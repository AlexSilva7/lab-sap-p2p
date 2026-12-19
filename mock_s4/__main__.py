"""Sobe a API mock: python -m mock_s4"""
import os

import uvicorn

from .dados import tabelas

if __name__ == "__main__":
    porta = int(os.environ.get("MOCK_PORTA", "8000"))
    tabelas()  # gera a base antes de abrir a porta
    print(f"API mock do S/4HANA no ar em http://localhost:{porta}  (Ctrl+C para parar)")
    uvicorn.run("mock_s4.app:app", host="127.0.0.1", port=porta, log_level="warning")
