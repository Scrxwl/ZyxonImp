# ZyxonImp

Hub local para apoiar uma pequena operação de importação: calcula custos em reais, sugere preços de venda, controla o estoque e registra vendas.

O projeto foi construído com Python e FastAPI, usa SQLite para persistência local e uma interface web renderizada com Jinja2. As cotações de USD, EUR e CNY são consultadas na AwesomeAPI.

## Funcionalidades

- conversão de USD, EUR e CNY para BRL;
- conversão independente do valor do produto e do frete;
- cálculo de impostos, outros custos, custo total e custo unitário;
- sugestão de preço pela margem desejada;
- cadastro, edição, listagem e exclusão de produtos;
- salvamento direto do resultado de uma importação no estoque;
- registro de vendas com redução automática do estoque;
- cancelamento de vendas com devolução das unidades;
- histórico permanente de vendas e cancelamentos;
- dashboard com valor do estoque, faturamento e lucro;
- documentação interativa da API pelo Swagger UI;
- testes automatizados com banco temporário e API externa simulada.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Backend | Python, FastAPI e Pydantic |
| Banco de dados | SQLite |
| Integração externa | HTTPX e AwesomeAPI |
| Frontend | Jinja2, HTML, CSS e JavaScript |
| Testes | Pytest e TestClient |

## Arquitetura

```text
Navegador
   |
   | HTML e requisições JSON
   v
Rotas FastAPI
   |
   +--> schemas.py: valida entradas e respostas
   +--> services/: regras de cálculo e integração cambial
   +--> crud.py: operações e transações do banco
   +--> templates/: páginas renderizadas pelo servidor
   |
   v
SQLite local
```

As responsabilidades foram separadas para evitar que regras financeiras, SQL e apresentação fiquem misturadas:

- `app/routers`: recebe as requisições e define os códigos HTTP;
- `app/services`: concentra conversões e regras de negócio;
- `app/crud.py`: controla a persistência e as transações;
- `app/schemas.py`: valida os dados com Pydantic;
- `app/templates` e `app/static`: formam a interface web;
- `tests`: protege os principais fluxos do sistema.

## Decisões técnicas

- Valores monetários são armazenados como centavos inteiros no SQLite para evitar erros de ponto flutuante.
- Os cálculos usam `Decimal` e arredondamento financeiro com duas casas decimais.
- A consulta cambial é assíncrona porque depende da resposta de um serviço externo.
- O cadastro da venda e a redução do estoque acontecem na mesma transação.
- Vendas canceladas não são apagadas: permanecem no histórico e suas unidades retornam ao estoque.
- Datas são armazenadas em UTC e convertidas para o horário local somente na exibição.
- O banco real é ignorado pelo Git; cada instalação cria seu próprio arquivo local.

## Como executar

Tenha o Python 3.11 ou mais recente instalado. Na raiz do projeto, crie o ambiente virtual:

```powershell
python -m venv .venv
```

No PowerShell, ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements-dev.txt
```

Inicie a aplicação:

```powershell
python -m uvicorn app.main:app --reload
```

Acesse:

- aplicação web: `http://127.0.0.1:8000`;
- documentação da API: `http://127.0.0.1:8000/docs`;
- verificação de funcionamento: `http://127.0.0.1:8000/status`.

O arquivo `data/zyxonimp.db` é criado automaticamente na primeira inicialização.

## Rotas principais da API

| Método | Rota | Finalidade |
|---|---|---|
| `GET` | `/exchange/{currency}?amount=100` | Converter um valor para BRL |
| `POST` | `/imports/calculate` | Calcular uma importação completa |
| `POST` | `/pricing/suggest` | Sugerir preço pela margem |
| `GET` | `/products` | Listar produtos |
| `POST` | `/products` | Cadastrar produto |
| `PUT` | `/products/{product_id}` | Atualizar produto |
| `DELETE` | `/products/{product_id}` | Excluir produto sem vendas |
| `GET` | `/sales` | Listar o histórico de vendas |
| `POST` | `/sales` | Registrar uma venda |
| `POST` | `/sales/{sale_id}/cancel` | Cancelar uma venda |

## Testes

Execute toda a suíte com:

```powershell
python -m pytest -q
```

Os testes usam um banco SQLite temporário. Eles não alteram o arquivo real e não dependem da internet, pois as respostas da API cambial são simuladas.

Mais detalhes estão em [TESTING.md](TESTING.md).

## Como reiniciar o banco local

Pare o servidor e mova o banco atual para manter um backup:

```powershell
Move-Item -LiteralPath .\data\zyxonimp.db -Destination .\data\zyxonimp-backup.db
```

Ao iniciar o servidor novamente, o sistema criará um banco vazio.

## Limites atuais

- A aplicação foi projetada para uso local e ainda não possui autenticação.
- A conversão de moedas precisa de acesso à internet.
- O SQLite atende bem ao uso local, mas um ambiente com vários usuários exigiria outra estratégia de persistência.

## Aprendizados demonstrados

Este projeto demonstra integração com API externa, programação assíncrona, modelagem relacional, transações, validação de dados, tratamento de erros HTTP, cálculos financeiros, integração entre frontend e backend e testes automatizados.
