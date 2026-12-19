"""Aula 2.1: variáveis e tipos, com o pedido de luvas da Metalúrgica Exemplo.

Os valores são os do pedido 4500001234, do jeito que a API manda:
códigos e números decimais chegam como texto. Este arquivo não precisa da mock no ar.
"""

# Variáveis: um nome que guarda um valor (como uma célula com nome)
pedido = "4500001234"               # str (texto): código, não se faz conta com ele
fornecedor = "Fornecedora Alfa Ltda."
quantidade = 500                    # int (número inteiro)
preco_texto = "12.50"               # str: é assim que a API manda o preço
pago = True                         # bool (verdadeiro ou falso)

# type() diz o tipo de cada valor, como o ÉTEXTO e o ÉNÚM do Excel
print("pedido:     ", type(pedido))
print("quantidade: ", type(quantidade))
print("preco_texto:", type(preco_texto))
print("pago:       ", type(pago))

# A armadilha: texto vezes número repete o texto, não faz a conta
print("Texto vezes 3:", preco_texto * 3)

# A solução: converter o texto em número decimal (float)
preco = float(preco_texto)
valor = quantidade * preco          # como =B2*C2 no Excel
print("Preço convertido:", preco, type(preco))
print("Valor do pedido:", valor)

# Códigos ficam como texto: assim os zeros à esquerda não somem
requisicao = "0010000123"
print("Requisição como texto: ", requisicao)
print("Requisição como número:", int(requisicao))
