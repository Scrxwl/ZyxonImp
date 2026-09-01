# Testes automatizados

## Preparação

Com o ambiente virtual ativo, instale as dependências de desenvolvimento:

```powershell
python -m pip install -r requirements-dev.txt
```

## Execução

Na raiz do projeto, execute:

```powershell
python -m pytest -q
```

Para exibir o nome de cada teste:

```powershell
python -m pytest -v
```

## Organização

| Arquivo | Cobertura |
|---|---|
| `tests/test_money.py` | Conversões monetárias e arredondamento |
| `tests/test_database.py` | Inicialização do SQLite e chaves estrangeiras |
| `tests/test_crud.py` | Criação, leitura, listagem, atualização e exclusão |
| `tests/test_exchange.py` | Normalização, leitura da cotação e erros externos |
| `tests/test_import_cost.py` | Custo total e custo unitário de importação |
| `tests/test_sales.py` | Faturamento, custo e lucro das vendas |
| `tests/test_dates.py` | Interpretação de UTC e conversão para o horário local |
| `tests/test_routes.py` | Rotas, validações e códigos HTTP |

## Isolamento

Cada teste que utiliza persistência recebe um banco SQLite temporário. O arquivo real `data/zyxonimp.db` não é alterado.

As respostas da AwesomeAPI são simuladas. A suíte não depende da internet nem do valor atual das moedas.
