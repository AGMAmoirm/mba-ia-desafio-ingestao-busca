# Validação do desafio 04.02

Execuções locais em 19 e 20/12/2026 com Docker Desktop, Python 3.12 e o PDF do repositório base (commit `dba3926`).

| Verificação | Resultado observado |
|---|---|
| Subida com Compose | Serviços `cli` e `postgres` ativos. PostgreSQL saudável na porta local 55432. |
| Extensão instalada | A consulta a `pg_extension` retornou `vector 1.0.0`. |
| Divisão do PDF oficial | 67 trechos. O maior tinha 999 caracteres. |
| Duas ingestões na mesma coleção de teste | 67 registros após a segunda execução. |
| Busca e montagem do prompt | Busca no pgvector e envio dos dez textos recuperados ao modelo simulado passaram. |
| Coleção vazia | Recusa exata, sem invocar o modelo. |
| Ingestão com Gemini Embedding 001 | PostgreSQL confirmou 67 vetores, todos com 3.072 dimensões. |
| Chat com Gemini 3.1 Flash-Lite | Quatro casos aprovados, código de saída 0. |

A suíte usa embeddings determinísticos e um chat simulado. As coleções de teste são removidas ao terminar. Para reproduzir a suíte e executar os quatro casos da CLI com o provedor, siga o [README](../README.md).

## Execução real em 20/12/2026

O primeiro envio excedeu a cota por minuto de embeddings. A ingestão passou a dividir os textos em lotes de até 12 e a aguardar 61 segundos antes de repetir o lote afetado. A consulta ao banco confirmou 67 linhas. O trecho da Alfa Agronegócio Indústria na página 1 contém o ano de fundação 1931.

Saída de `docker compose exec -T cli python tests/aceite_cli.py` com o PDF original e a API Gemini.

```text
PASSOU | Em que ano foi fundada a Alfa Agronegócio Indústria?
A Alfa Agronegócio Indústria foi fundada em 1931.
PASSOU | Qual é a capital da França?
Não tenho informações necessárias para responder sua pergunta.
PASSOU | Quantos clientes temos em 2024?
Não tenho informações necessárias para responder sua pergunta.
PASSOU | Você acha isso bom ou ruim?
Não tenho informações necessárias para responder sua pergunta.
```


## Revisão independente

O avaliador local repetiu os três testes automatizados e conferiu os 67 vetores de 3.072 dimensões na coleção correspondente ao hash do PDF. O parecer foi favorável à entrega local. A revisão examinou as quatro respostas registradas acima sem repetir as chamadas pagas.
