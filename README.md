# Busca semântica sobre um PDF de empresas

Entrega do desafio 04.02 do MBA em Engenharia de IA. O chat consulta o PDF oficial, que lista empresas, faturamento e ano de fundação. Experimente perguntar “Em que ano foi fundada a Alfa Agronegócio Indústria?”. O valor de referência na página 1 é **1931**. Para “Quantos clientes temos em 2024?”, a resposta esperada é **Não tenho informações necessárias para responder sua pergunta.**

## Executar com Python no host (ordem do enunciado)

Requisitos: Python **3.11 ou superior** (o `numpy==2.3.2` fixado em `requirements.txt` não instala em 3.10), Docker com Compose v2 e uma chave do Google AI Studio com acesso aos modelos configurados. Na raiz do projeto, copie `.env.example` para `.env` (Linux/macOS: `cp .env.example .env`; PowerShell: `Copy-Item .env.example .env`) e preencha `GOOGLE_API_KEY`. A ingestão envia o texto do PDF ao provedor e a consulta envia a pergunta e os trechos recuperados.

```sh
docker compose up -d --wait          # sobe só o PostgreSQL + pgvector
python3 -m venv venv
source venv/bin/activate             # PowerShell: .\venv\Scripts\Activate.ps1
python3 -m pip install -r requirements.txt
python3 src/ingest.py
python3 src/chat.py
```

Com o venv ativo, `python` e `python3` apontam para o mesmo interpretador; no Windows use `python`. Digite `/sair` para fechar o chat.

## Executar tudo em contêiner (alternativa)

O serviço `cli` fica no perfil `cli` do Compose, para que `docker compose up -d` (fluxo do enunciado) suba só o banco e uma falha de build da imagem Python nunca impeça o PostgreSQL de subir. Para usar a CLI em contêiner, ative o perfil:

```sh
docker compose --profile cli up -d --build --wait
docker compose exec cli python src/ingest.py
docker compose exec cli python src/chat.py
```

O grupo **mba-04-02-ingestao-busca** reúne o serviço `cli`, onde os scripts ficam disponíveis, e `postgres`, com pgvector e volume persistente. Para conferir o estado use `docker compose --profile cli ps`. Para pausar ou retomar use `docker compose --profile cli stop` e `docker compose --profile cli start`. Se preferir não repetir a flag, defina `COMPOSE_PROFILES=cli` no `.env`.

### Diferenças em relação ao `docker-compose.yml` do repositório base

| Base | Esta entrega | Por quê |
|---|---|---|
| Porta `5432:5432` em todas as interfaces | `127.0.0.1:${POSTGRES_PORT:-55432}:5432` | A 5432 costuma estar ocupada por um PostgreSQL local; a porta alta evita o conflito e o bind em `127.0.0.1` não expõe o banco (senha `postgres`) à rede. A porta é configurável por `POSTGRES_PORT` no `.env`, e `src/settings.py` usa o mesmo valor. |
| `container_name: postgres_rag` | Sem `container_name` | Nomes fixos colidem entre projetos no mesmo Docker. O Compose gera `mba-04-02-ingestao-busca-postgres-1`. |
| Serviço `bootstrap_vector_ext` (contêiner extra que roda `CREATE EXTENSION`) | `init.sql` montado em `/docker-entrypoint-initdb.d` | Mesmo efeito (`CREATE EXTENSION IF NOT EXISTS vector`) na criação do volume, sem um contêiner que termina com código de saída e polui `docker compose ps`. O `langchain_postgres` também cria a extensão se ela faltar. |
| — | Serviço `cli` no perfil `cli` | Execução opcional dos scripts em contêiner (Python 3.12), sem instalar nada no host. |

Para voltar à porta do enunciado, use `POSTGRES_PORT=5432` no `.env` e rode `docker compose up -d --wait`.

## Como a busca funciona

1. `src/ingest.py` lê cada página com PyPDFLoader e divide o texto com RecursiveCharacterTextSplitter de 1.000 caracteres e sobreposição configurada de 150. Cada trecho conserva a página e o nome do arquivo.
2. O LangChain solicita embeddings e grava os vetores no PostgreSQL. O nome da coleção inclui o modelo e o hash do PDF. Reingerir o mesmo documento usa os mesmos IDs; trocar o PDF ou o modelo seleciona outra coleção. Execute a ingestão novamente após essa troca.
3. `src/search.py` recupera os dez vizinhos com `similarity_search_with_score`, concatena os textos no prompt do enunciado e envia ao modelo **apenas esse prompt**, como mensagem única, sem mensagem de sistema adicional. A CLI imprime a resposta do modelo.
4. Se a coleção do PDF e do modelo configurados estiver vazia, `src/chat.py` encerra com o aviso para rodar `src/ingest.py` antes, em vez de responder a recusa padrão a todas as perguntas.
5. Erros do provedor ou da rede (429, 503, timeout) não derrubam a CLI: o cliente do chat repete a chamada em backoff exponencial (`GEMINI_CHAT_MAX_RETRIES`, padrão 3) e, se ainda falhar, a CLI mostra `ERRO: ...` no stderr e aceita a próxima pergunta.

### Coleções e reingestão

O nome da coleção é `mba-04-02:<modelo de embeddings>:<sha256 do PDF>`, o que evita misturar vetores de dimensões diferentes. Reingerir usa IDs determinísticos (`uuid5` da coleção e da posição do trecho), com upsert. Se uma mudança de divisão gerar menos trechos, a ingestão remove da coleção os IDs que não foram regravados, então não sobram trechos antigos na busca. Trocar o PDF ou o modelo cria outra coleção; a anterior fica no banco, sem uso. Para listar e apagar coleções antigas:

```sh
docker compose exec postgres psql -U postgres -d rag -c "SELECT name FROM langchain_pg_collection;"
docker compose exec postgres psql -U postgres -d rag -c "DELETE FROM langchain_pg_collection WHERE name = '<nome antigo>';"
```

Os vetores da coleção apagada saem junto (`ON DELETE CASCADE`). Para recomeçar do zero, `docker compose down -v` apaga o volume do banco.

O projeto usa [Gemini Embedding 001](https://ai.google.dev/gemini-api/docs/embeddings) para os vetores e [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models) para as respostas. Em `src/settings.py`, cada lote tem até 12 trechos com a tarefa `RETRIEVAL_DOCUMENT`. As perguntas usam `RETRIEVAL_QUERY`. Nos embeddings, se o Google retornar `ResourceExhausted`, a rotina repete apenas a operação afetada após 61 segundos, até três tentativas no total. Para trocar de modelo, verifique a compatibilidade com os tipos de tarefa e o cliente LangChain fixado no projeto.

## Reproduzir a validação

A suíte de integração usa o PDF e o PostgreSQL do desafio. Cria uma coleção temporária por teste e usa substitutos locais para os modelos, sem chamadas pagas.

```sh
python3 -m unittest discover -s tests -v                              # no host, com o venv ativo
docker compose exec -T cli python -m unittest discover -s tests -v    # ou no contêiner (perfil cli)
```

Após a ingestão com o Gemini, o comando abaixo abre a CLI em um subprocesso e verifica quatro respostas, incluindo os três exemplos de recusa do enunciado. As consultas consomem a cota da chave configurada. O processo retorna código diferente de zero se algum caso falhar.

```sh
docker compose exec -T cli python tests/aceite_cli.py
```

[Resultados observados](evidencias/validacao.md) · [Base do desafio](https://github.com/devfullcycle/mba-ia-desafio-ingestao-busca)
