# API de cobranças Pix

Criei esta API para cadastrar e consultar cobranças Pix. Usei Python com FastAPI para as rotas, SQLite para guardar as transações e o sandbox do Asaas para gerar as cobranças de teste.

A API recebe o valor em centavos. Por exemplo, para criar uma cobrança de R$ 15,90, o valor enviado é `1590`. Escolhi esse formato para trabalhar com números inteiros na entrada e no banco. A conversão para reais acontece na chamada ao Asaas.

## Como rodar o projeto

Desenvolvi e testei o projeto no Windows com Python 3.15.2. Os comandos abaixo são para PowerShell.

```powershell
git clone https://github.com/vicentewncosta/case.git
cd case

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Copy-Item .env.example .env
```

Para criar uma cobrança no sandbox, preencha estas duas variáveis no arquivo `.env`:

| Variável | O que colocar |
| --- | --- |
| `ASAAS_API_KEY` | Chave de API gerada na sua conta de sandbox do Asaas |
| `ASAAS_CUSTOMER_ID` | ID de um cliente de teste cadastrado nessa mesma conta. Começa com `cus_` |

Para simplificar o desafio, usei um cliente de teste configurado por ambiente. Todas as cobranças criadas pela API ficam vinculadas a ele. A chave fica no `.env` local, que é ignorado pelo Git. [Guia de chaves do Asaas](https://docs.asaas.com/docs/chaves-de-api) · [Cadastro de clientes](https://docs.asaas.com/docs/criando-um-cliente)

Para iniciar o servidor:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Ao iniciar, a aplicação cria a tabela de pagamentos no arquivo `payments.sqlite3`, na raiz do projeto. Os registros continuam disponíveis depois de reiniciar o servidor.

## Como testar pelo Swagger

Com o servidor rodando, abra o [Swagger UI](http://127.0.0.1:8000/docs).

1. Execute `GET /health`. A resposta esperada é `200` com `{"status": "ok"}`.
2. Abra `POST /payments`, clique em **Try it out** e envie `{"amount_cents": 1590}`.
3. Na resposta `201`, copie o campo `id`.
4. Abra `GET /payments/{payment_id}`, cole esse ID e execute. A consulta deve retornar `200` com o registro salvo no SQLite.

Exemplo de resposta da criação, com IDs ilustrativos:

```json
{
  "id": "885aa729-c25a-4878-bb71-adfcd79ad8f3",
  "amount_cents": 1590,
  "status": "pending",
  "provider_id": "pay_exemplo"
}
```

O `id` é o UUID gerado pela minha API. O `provider_id` identifica a cobrança no Asaas. O `GET` consulta o estado salvo localmente na tentativa de criação. A atualização posterior do pagamento via webhook fica como melhoria futura.

## O que acontece durante a criação

Primeiro, gravo a tentativa no SQLite com o status `processing`. Depois, envio a cobrança Pix ao Asaas, com vencimento para o dia seguinte. Uso o UUID local como `externalReference` para conseguir localizar a mesma tentativa no gateway.

Quando o Asaas responde com sucesso, salvo o `provider_id` e o status retornado. Dois casos influenciaram a forma como tratei os erros:

- **Recusa pelo gateway:** se o Asaas responde `400`, gravo `failed`. A API responde `502` e devolve o ID local em `detail.id`, para que a tentativa possa ser consultada.
- **Timeout:** a API responde `504` e mantém `processing`. Nesse caso, a cobrança pode ter sido criada antes de a resposta se perder. Antes de repetir o `POST`, é importante consultar a referência no gateway, pois uma nova chamada gera outra tentativa.

Para conferir a validação pelo Swagger, experimente enviar `{"amount_cents": 0}`. O retorno esperado é `422`. Na consulta por ID, um UUID válido que não existe retorna `404`.

## Organização do código

| Arquivo | Responsabilidade |
| --- | --- |
| `app/main.py` | Inicialização da aplicação, rotas e respostas HTTP |
| `app/schemas.py` | Validação da entrada com Pydantic e modelos de resposta do Swagger |
| `app/database.py` | Criação da tabela, gravação e consulta dos pagamentos |
| `app/gateway.py` | Chamada HTTP ao sandbox do Asaas usando HTTPX |
| `tests/test_payments_timeout.py` | Testes de timeout e recusa da cobrança |

## Testes automatizados

Na raiz do projeto, execute:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os testes usam um SQLite temporário e simulam a resposta do gateway, então podem ser executados sem credenciais do Asaas. Eles verificam tanto o erro devolvido pelo `POST` quanto o estado que aparece no `GET` depois da falha.

## Uso de inteligência artificial

Usei o ChatGPT/Codex como apoio para dividir o desafio em etapas, entender erros do Python e revisar trechos das rotas, da integração e dos testes. Também usei a ferramenta para organizar este README.

Durante o desenvolvimento, conferi as respostas pelo Swagger, consultei os registros no SQLite e executei os testes automatizados. Na integração com o Asaas, validei a criação de uma cobrança de R$ 15,90 no sandbox e a consulta pela referência enviada.