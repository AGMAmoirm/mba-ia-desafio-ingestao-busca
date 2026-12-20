# Busca semântica sobre um PDF de empresas

Entrega do desafio 04.02 do MBA em Engenharia de IA. O chat consulta o PDF oficial, que lista empresas, faturamento e ano de fundação. Experimente perguntar “Em que ano foi fundada a Alfa Agronegócio Indústria?”. O valor de referência na página 1 é **1931**. Para “Quantos clientes temos em 2024?”, a resposta esperada é **Não tenho informações necessárias para responder sua pergunta.**

## Executar com Docker Desktop

Use Docker com Compose v2 e uma chave do Google AI Studio com acesso aos modelos configurados. Na raiz do projeto, copie `.env.example` para `.env` (PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`). Preencha `GOOGLE_API_KEY` nesse arquivo. A ingestão envia o texto do PDF ao provedor e a consulta envia a pergunta e os trechos recuperados.

```sh
docker compose up -d --build --wait
docker compose exec cli python src/ingest.py
docker compose exec cli python src/chat.py
```

Digite `/sair` para fechar o chat. O grupo **mba-04-02-ingestao-busca** reúne o serviço `cli`, onde os scripts ficam disponíveis, e `postgres`, com pgvector e volume persistente. O banco é acessível na máquina por `127.0.0.1:55432`. Em caso de conflito, ajuste `POSTGRES_PORT` no `.env`. Após editar o arquivo, execute `docker compose up -d --wait` para aplicar a configuração. Para conferir o estado use `docker compose ps`. Para pausar ou retomar use `docker compose stop` e `docker compose start`.

## Executar com Python no host

Com Python 3.12, o mesmo `.env` e Docker disponíveis, inicie apenas o banco e crie o ambiente virtual:

```sh
docker compose up -d --wait postgres
python -m venv venv
```

Ative com `.\venv\Scripts\Activate.ps1` no PowerShell ou `source venv/bin/activate` em Linux/macOS. Em seguida:

```sh
python -m pip install -r requirements.txt
python src/ingest.py
python src/chat.py
```

## Como a busca funciona

1. `src/ingest.py` lê cada página com PyPDFLoader e divide o texto com RecursiveCharacterTextSplitter de 1.000 caracteres e sobreposição configurada de 150. Cada trecho conserva a página e o nome do arquivo.
2. O LangChain solicita embeddings e grava os vetores no PostgreSQL. O nome da coleção inclui o modelo e o hash do PDF. Reingerir o mesmo documento usa os mesmos IDs; trocar o PDF ou o modelo seleciona outra coleção. Execute a ingestão novamente após essa troca.
3. `src/search.py` recupera os dez vizinhos com `similarity_search_with_score` e concatena os textos no prompt do enunciado. A CLI imprime a resposta do modelo. Uma coleção vazia retorna a frase de recusa. Antes de usar o chat, confira a mensagem de ingestão concluída.

O projeto usa [Gemini Embedding 001](https://ai.google.dev/gemini-api/docs/embeddings) para os vetores e [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models) para as respostas. Em `src/settings.py`, cada lote tem até 12 trechos com a tarefa `RETRIEVAL_DOCUMENT`. As perguntas usam `RETRIEVAL_QUERY`. Se o Google retornar `ResourceExhausted`, a rotina repete apenas a operação afetada após 61 segundos, até três tentativas no total. Para trocar de modelo, verifique a compatibilidade com os tipos de tarefa e o cliente LangChain fixado no projeto.

## Reproduzir a avaliação

A suíte de integração usa o PDF e o PostgreSQL do desafio. Cria uma coleção temporária por teste e usa substitutos locais para os modelos, sem chamadas pagas.

```sh
docker compose exec -T cli python -m unittest discover -s tests -v
```

Após a ingestão com o Gemini, o comando abaixo abre a CLI em um subprocesso e verifica quatro respostas, incluindo os três exemplos de recusa do enunciado. As consultas consomem a cota da chave configurada. O processo retorna código diferente de zero se algum caso falhar.

```sh
docker compose exec -T cli python tests/aceite_cli.py
```

[Resultados observados](evidencias/validacao.md) · [Base do desafio](https://github.com/devfullcycle/mba-ia-desafio-ingestao-busca)
