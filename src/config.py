DB_HOST = "localhost"
DB_PORT = "5433"  # le port exact de PostgreSQL 18
DB_NAME = "data_governance_ai"
DB_USER = "dg_user"
DB_PASSWORD = "12345"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
# Optional path to Ollama executable or CLI. Can be left None to use system PATH.
OLLAMA_PATH = r"C:\Users\Lalaina Tag\AppData\Local\Programs\Ollama\Ollama.exe"
