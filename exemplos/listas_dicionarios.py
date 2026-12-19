"""Aula 2.2: listas, dicionários e o laço for, com itens de pedido da Metalúrgica Exemplo.

Os itens são os da API A_PurchaseOrderItem, do jeito que ela responde (números como texto).
Este arquivo não precisa da mock no ar.
"""

# Lista: uma sequência de valores, como uma coluna do Excel
quantidades = [1760, 290, 500]
print("Primeira quantidade:", quantidades[0])   # o índice começa no zero
print("Tamanho da lista:", len(quantidades))     # como o CONT.VALORES
quantidades.append(100)                          # acrescenta no final
print("Lista depois do append:", quantidades)

# Dicionário: pares de chave e valor, como uma linha com cabeçalho
item = {"PurchaseOrder": "4500001234", "Material": "MAT-0042",
        "OrderQuantity": "500", "NetPriceAmount": "12.50"}
print("Material do item:", item["Material"])

# Lista de dicionários: uma tabela. É o formato de resposta.json()["d"]["results"]
itens = [
    {"PurchaseOrder": "4500001000", "Material": "MAT-0110", "OrderQuantity": "1760", "NetPriceAmount": "8.77"},
    {"PurchaseOrder": "4500001000", "Material": "MAT-0301", "OrderQuantity": "290", "NetPriceAmount": "25.95"},
    {"PurchaseOrder": "4500001234", "Material": "MAT-0042", "OrderQuantity": "500", "NetPriceAmount": "12.50"},
]

# Laço for: repete o bloco recuado para cada item, como arrastar uma fórmula
total = 0
for item in itens:
    valor = float(item["OrderQuantity"]) * float(item["NetPriceAmount"])
    print(item["PurchaseOrder"], item["Material"], valor)
    total = total + valor

print("Total dos itens:", round(total, 2))       # round arredonda, como o ARRED
