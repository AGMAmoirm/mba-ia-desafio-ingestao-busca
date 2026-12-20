"""Integração com o PDF e o pgvector reais. Os modelos são substitutos de teste."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from uuid import uuid4

from langchain_core.embeddings import DeterministicFakeEmbedding

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ingest import ingest_pdf, read_chunks
from search import REFUSAL, answer
from settings import EmbeddingsBusca, GoogleGenerativeAIEmbeddings, open_store


class GeminiTest(unittest.TestCase):
    def test_lotes_e_tipos_de_recuperacao(self):
        modelo = EmbeddingsBusca.model_construct(model="models/gemini-embedding-001")
        textos = [str(i) for i in range(25)]
        with patch.object(GoogleGenerativeAIEmbeddings, "embed_documents") as enviar:
            enviar.side_effect = lambda lote, **kwargs: [[int(x)] for x in lote]
            self.assertEqual(modelo.embed_documents(textos), [[i] for i in range(25)])
            self.assertEqual([len(c.args[0]) for c in enviar.call_args_list], [12, 12, 1])
            for chamada in enviar.call_args_list:
                self.assertEqual(chamada.kwargs["task_type"], "RETRIEVAL_DOCUMENT")
        with patch.object(GoogleGenerativeAIEmbeddings, "embed_query") as perguntar:
            modelo.embed_query("ano")
            perguntar.assert_called_once_with("ano", task_type="RETRIEVAL_QUERY")


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.store = open_store(DeterministicFakeEmbedding(size=16), f"teste-{uuid4()}")
        self.addCleanup(self.store.delete_collection)

    def test_indice_vazio_recusa_sem_chamar_modelo(self):
        model = Mock()
        self.assertEqual(answer("Pergunta", self.store, model), REFUSAL)
        model.invoke.assert_not_called()

    def test_ingestao_repetida_busca_e_prompt(self):
        chunks = read_chunks()
        self.assertGreaterEqual(len(chunks), 10)
        self.assertLessEqual(max(len(c.page_content) for c in chunks), 1000)
        self.assertEqual(ingest_pdf(self.store), len(chunks))
        self.assertEqual(ingest_pdf(self.store), len(chunks))
        query = chunks[0].page_content
        hits = self.store.similarity_search_with_score(query, k=len(chunks) + 1)
        self.assertEqual(len(hits), len(chunks))
        self.assertEqual(hits[0][0].page_content, query)
        self.assertEqual(hits[0][0].metadata["source"], "document.pdf")
        model = Mock()
        model.invoke.return_value.content = "Resposta de teste"
        self.assertEqual(answer(query, self.store, model), "Resposta de teste")
        prompt = model.invoke.call_args.args[0][-1][1]
        expected = "\n\n".join(doc.page_content for doc, _ in hits[:10])
        self.assertIn(expected, prompt)
        self.assertIn(REFUSAL, prompt)
        print(f"PDF: {len(chunks)} trechos; maior: {max(len(c.page_content) for c in chunks)} caracteres; "
              f"linhas após duas ingestões: {len(hits)}; contexto: 10 trechos.")
