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

Essa saída foi obtida com a versão que ainda enviava uma mensagem de sistema adicional ao modelo (removida em 21/12/2026).

## Execução em 21/12/2026, após as correções

Mudanças: só o prompt do enunciado vai ao modelo; a CLI não cai com erro do provedor; o chat avisa quando a coleção está vazia; a reingestão remove trechos obsoletos; o serviço `cli` passou para o perfil `cli` do Compose.

Saída de `docker compose exec -T cli python -m unittest discover -s tests -v` (embeddings determinísticos e modelo simulado, sem chamadas pagas):

```text
test_lotes_e_tipos_de_recuperacao (test_pipeline.GeminiTest.test_lotes_e_tipos_de_recuperacao) ... ok
test_erro_do_modelo_nao_derruba_a_cli (test_pipeline.PipelineTest.test_erro_do_modelo_nao_derruba_a_cli) ... ok
test_indice_vazio_recusa_sem_chamar_modelo (test_pipeline.PipelineTest.test_indice_vazio_recusa_sem_chamar_modelo) ... ok
test_ingestao_repetida_busca_e_prompt (test_pipeline.PipelineTest.test_ingestao_repetida_busca_e_prompt) ... PDF: 67 trechos; maior: 999 caracteres; linhas após duas ingestões: 67; contexto: 10 trechos.
ok
test_reingestao_remove_trechos_obsoletos (test_pipeline.PipelineTest.test_reingestao_remove_trechos_obsoletos) ... ok

----------------------------------------------------------------------
Ran 5 tests in 6.721s

OK
```

Com um modelo de embeddings sem coleção ingerida, `python src/chat.py` encerrou com código 1 e a mensagem ``Nenhum trecho ingerido para document.pdf com o modelo configurado. Rode `python src/ingest.py` antes de abrir o chat.`` A coleção do Gemini continuou com 67 trechos. O aceite pago (`tests/aceite_cli.py`) não foi repetido nesta data, para não consumir cota.
