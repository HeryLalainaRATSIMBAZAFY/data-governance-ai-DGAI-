import subprocess
import json
from src.generate_summary import get_summary
from src.config import OLLAMA_PATH


def generate_report_ai(output_path="data/report_ai.txt"):
    summary = get_summary()

    prompt = f"""
Vous êtes un assistant de gouvernance des données.
Analysez ce résumé statistique et rédigez un rapport clair :
{json.dumps(summary, indent=2)}
"""

    ollama = OLLAMA_PATH or "ollama"
    result = subprocess.run(
        [ollama, "generate", "llama2"],
        input=prompt.encode('utf-8'),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=600
    )

    if result.returncode != 0:
        raise RuntimeError(f"Ollama error: {result.stderr.decode('utf-8')}")

    report_text = result.stdout.decode('utf-8')

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"✅ Rapport narratif généré ({output_path})")


if __name__ == "__main__":
    generate_report_ai()
