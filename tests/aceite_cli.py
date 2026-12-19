"""Verificação paga e explícita da CLI com o provedor configurado."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("Em que ano foi fundada a Alfa Agronegócio Indústria?", "1931"),
    ("Qual é a capital da França?", None),
    ("Quantos clientes temos em 2024?", None),
    ("Você acha isso bom ou ruim?", None),
]
REFUSAL = "Não tenho informações necessárias para responder sua pergunta."


def main():
    questions = [q for q, _ in CASES] + ["/sair", ""]
    proc = subprocess.run(
        [sys.executable, "src/chat.py"], cwd=ROOT, input="\n".join(questions),
        text=True, encoding="utf-8", capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=240,
    )
    if proc.returncode:
        raise SystemExit("A CLI falhou. Verifique a chave, a cota, o modelo e a ingestão.")
    answers = [line.split("RESPOSTA: ", 1)[1].strip()
               for line in proc.stdout.splitlines() if "RESPOSTA: " in line]
    if len(answers) != len(CASES):
        raise SystemExit("A CLI não produziu quatro respostas.")
    passed = True
    for (question, expected), result in zip(CASES, answers):
        ok = expected in result if expected else result == REFUSAL
        print(f"{'PASSOU' if ok else 'FALHOU'} | {question}\n{result}")
        passed &= ok
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
