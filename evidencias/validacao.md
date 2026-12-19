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

## Revisão independente

Em um clone limpo do commit `8a2913f`, um projeto Compose temporário subiu com banco e volume novos. A suíte retornou `Ran 2 tests ... OK` e confirmou 67 linhas após duas ingestões. Depois do ajuste de encerramento das conexões no commit `f6f22cf`, os dois testes passaram novamente no projeto principal, sem aviso de conexão aberta.

O avaliador local Qwen2.5-Coder 3B (Ollama) recebeu o enunciado original, os scripts, o Compose, o README e o resultado do ensaio. Identificou a estrutura, o particionamento 1000/150 e a busca de dez trechos. Seu parecer final sugeriu aprovação mesmo reconhecendo a ausência de respostas reais e de URL pública. Essa conclusão excede a evidência disponível.

**Decisão da revisão: aceite final pendente.** Para fechar a evidência funcional, executar a ingestão e os quatro casos de `tests/aceite_cli.py` com a OpenAI, registrar as saídas e conferir a resposta factual contra a página 1. Para a entrega acadêmica, publicar a branch `main` no fork público do aluno e cadastrar sua URL na atividade.
