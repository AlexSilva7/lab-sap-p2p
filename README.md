# Laboratório: API mock do S/4HANA

Laboratório do curso **Dados do SAP S/4HANA com Python, do pedido ao pagamento**.

Esta API imita a leitura das APIs OData V2 do S/4HANA (pedidos, requisições, entradas de mercadoria,
faturas de fornecedor, partidas contábeis e fornecedores). Assim você pratica sem acesso a um SAP real.
Se a sua empresa já publica essas APIs no BTP, o seu código continua o mesmo: troque só o endereço e as credenciais.

Todos os dados são fictícios e gerados com uma semente fixa, para todo aluno ver os mesmos números das aulas.
Curso independente, sem vínculo com a SAP SE. SAP e S/4HANA são marcas da SAP SE.

## Como subir

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Mac e Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m mock_s4
```

Abra http://localhost:8000 no navegador. Usuário `aluno`, senha `sap123`.

## Primeira chamada

Com a mock no ar, em outro terminal (com o ambiente ativo):

```bash
python exemplos/primeira_chamada.py
```

## Exemplos das aulas

| Aula | Arquivo | Precisa da mock no ar? |
| --- | --- | --- |
| 1.3 | `exemplos/primeira_chamada.py` | sim |
| 2.1 | `exemplos/tipos.py` | não |
| 2.2 | `exemplos/listas_dicionarios.py` | não |
| 2.3 | `exemplos/pandas_ler.py` | sim |
| 2.4 | `exemplos/pandas_filtrar.py` | sim |
| 2.5 | `exemplos/pandas_agrupar.py` | sim |
| 2.6 | `exemplos/pandas_juntar.py` | sim |
| 2.7 | `exemplos/pandas_exportar.py` | sim (gera arquivos .xlsx e .csv na pasta em que você rodar) |
| 3.6 | `exemplos/seguir_pedido.py` | sim |
| 4.2 | `exemplos/ler_metadata.py` | sim |
| 4.5 | `exemplos/contar_registros.py` | sim |
| 4.6 | `exemplos/conferir_api.py` | sim |
| 5.1 | `exemplos/funcao_buscar.py` | sim |
| 5.2 | `exemplos/filtrar_api.py` | sim |
| 5.3 | `exemplos/escolher_campos.py` | sim |
| 5.4 | `exemplos/expandir_itens.py` | sim |
| 5.5 | `exemplos/paginar.py` | sim, de preferência com `--pagina 200` |
| 5.6 | `exemplos/converter_tipos.py` | sim |
| 5.7 | `exemplos/tratar_erros.py` | sim, de preferência com `--falhas` |
| 5.8 | `exemplos/usar_cliente.py` (usa `exemplos/cliente_sap.py`) | sim |
| 6.1 | `exemplos/conferir_chaves.py` | sim |
| 6.2 | `exemplos/juntar_errado.py` | sim |
| 6.3 | `exemplos/pedidos_entradas.py` | sim |
| 6.4 | `exemplos/faturas_vencimento.py` | sim |
| 6.5 | `exemplos/pagamento_item.py` | sim |
| 6.6 | `exemplos/casos_especiais.py` | sim, com `--casos` |
| 6.7 | `exemplos/gerar_base.py` | sim (gera `base_p2p.xlsx` na pasta em que você rodar) |
| 7.1 | `exemplos/situacao_faturas.py` | sim |
| 7.2 | `exemplos/pagamentos_fornecedor.py` | sim |
| 7.3 | `exemplos/aging_faixas.py` | sim |
| 7.4 | `exemplos/aging_fornecedor.py` | sim |
| 7.5 | `exemplos/pagamos_em_dia.py` | sim |
| 7.6 | `exemplos/lead_time.py` | sim |
| 7.7 | `exemplos/relatorio_pagamentos.py` | sim (gera `relatorio_pagamentos.xlsx` na pasta em que você rodar) |
| 8.1 | `exemplos/fontes_forecast.py` | sim |
| 8.2 | `exemplos/faturas_semana.py` | sim |
| 8.3 | `exemplos/recebido_sem_fatura.py` | sim |
| 8.4 | `exemplos/pedidos_a_receber.py` | sim |
| 8.5 | `exemplos/projecao_caixa.py` | sim |
| 8.6 | `exemplos/testar_forecast.py` | sim |
| 8.7 | `exemplos/relatorio_forecast.py` | sim (gera `forecast_2026-11-30.xlsx` na pasta em que você rodar) |
| 9.1 | `exemplos/tres_pontas.py` | sim |
| 9.2 | `exemplos/preco_divergente.py` | sim |
| 9.3 | `exemplos/cobrado_a_mais.py` | sim |
| 9.4 | `exemplos/nota_repetida.py` | sim |
| 9.5 | `exemplos/fatura_sem_pedido.py` | sim |
| 9.6 | `exemplos/lista_excecoes.py` | sim |
| 9.7 | `exemplos/relatorio_excecoes.py` | sim (gera `excecoes_2026-11-30.xlsx` na pasta em que você rodar) |

Os exemplos do módulo 6 usam `exemplos/base_p2p.py`, que monta a base com pedido, entrada, fatura e pagamento.
Os do módulo 7 usam também `exemplos/pagamentos.py`, com as regras do relatório: status, dias de atraso e aging.
Os do módulo 8 usam também `exemplos/forecast.py`, com a projeção de caixa: dias de pagamento, feriados e limites para ajustar.
Os do módulo 9 usam também `exemplos/controles.py`, com os controles e os limites para ajustar: preço, quantidade, nota repetida e fatura sem pedido.
Para ver os mesmos números das aulas do módulo 8, suba a mock sem `--casos`: a devolução incluída ali acrescenta R$ 250,00 a receber.

## Serviços

| Serviço | Entidades |
| --- | --- |
| `API_BUSINESS_PARTNER` | `A_Supplier` |
| `API_PURCHASEREQ_PROCESS_SRV` | `A_PurchaseRequisitionHeader`, `A_PurchaseRequisitionItem` |
| `API_PURCHASEORDER_PROCESS_SRV` | `A_PurchaseOrder`, `A_PurchaseOrderItem` |
| `API_MATERIAL_DOCUMENT_SRV` | `A_MaterialDocumentHeader`, `A_MaterialDocumentItem` |
| `API_SUPPLIERINVOICE_PROCESS_SRV` | `A_SupplierInvoice`, `A_SuplrInvcItemPurOrdRef` |
| `API_OPLACCTGDOCITEMCUBE_SRV` | `A_OperationalAcctgDocItemCube` |

Endereço base: `http://localhost:8000/sap/opu/odata/sap/<SERVIÇO>/<ENTIDADE>`

Consultas aceitas: `$filter` (eq, ne, gt, ge, lt, le, and, or, not, substringof, startswith, endswith),
`$select`, `$expand`, `$orderby`, `$top`, `$skip`, `$inlinecount=allpages`, `/$count`, `$metadata`
e acesso por chave, como `A_PurchaseOrder('4500001234')`. Acima de 1.000 registros, a resposta vem em
páginas, com o link `__next`, como no SAP.

Para treinar, a mock aceita três opções:

- `python -m mock_s4 --pagina 200`: no máximo 200 registros por resposta, para ver a paginação.
- `python -m mock_s4 --falhas`: a cada 3 chamadas, a primeira devolve o erro 503, para ver as novas tentativas.
- `python -m mock_s4 --casos`: inclui 5 pedidos com estorno, devolução, imposto retido e adiantamento (aula 6.6).
  Os outros dados não mudam.

A data de corte do laboratório ("hoje") é 30/11/2026. A mock imita o formato das APIs do SAP, mas não
todos os campos nem todo o comportamento delas.

## Fidelidade às APIs da SAP

Os nomes de serviço, de entidade, de campo e de navegação foram conferidos com os modelos oficiais que a SAP
distribui no SAP Cloud SDK (gerados a partir das especificações do SAP Business Accelerator Hub). A resposta segue
o formato JSON do OData V2 usado pelo SAP Gateway: `{"d": {"results": [...]}}`, datas como `/Date(ms)/` e
números decimais como texto.

Na autenticação, a mock usa usuário e senha (Basic). No BTP, é comum a API exigir OAuth 2.0: você pede um token
e manda esse token no cabeçalho, em vez da senha. O resto do código não muda.
