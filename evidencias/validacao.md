# Validação do desafio 04.02

Execução local em 19/12/2026 com Docker Desktop, Python 3.12 e o PDF do repositório base (commit `dba3926`).

| Verificação | Resultado observado |
|---|---|
| Subida com Compose | Serviços `cli` e `postgres` ativos. PostgreSQL saudável na porta local 55432. |
| Extensão instalada | A consulta a `pg_extension` retornou `vector 1.0.0`. |
| Divisão do PDF oficial | 67 trechos. O maior tinha 999 caracteres. |
| Duas ingestões na mesma coleção de teste | 67 registros após a segunda execução. |
| Busca e montagem do prompt | Busca no pgvector e envio dos dez textos recuperados ao modelo simulado passaram. |
| Coleção vazia | Recusa exata, sem invocar o modelo. |
| Resposta factual e três recusas da OpenAI | Aguardando execução com chave de API. |

A suíte usa embeddings determinísticos e um chat simulado. As coleções de teste são removidas ao terminar. Para reproduzir a suíte e executar os quatro casos da CLI com o provedor, siga o [README](../README.md).
