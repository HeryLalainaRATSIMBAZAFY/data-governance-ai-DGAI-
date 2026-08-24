import pandas as pd
from sqlalchemy import create_engine
from src.config import DATABASE_URL
import os

def ingest(file_path: str):
    if not os.path.exists(file_path):
        print(f"❌ Fichier introuvable : {file_path}")
        return

    # Détection de l'extension
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".csv":
        df = pd.read_csv(file_path)
    elif ext in [".xls", ".xlsx"]:
        df = pd.read_excel(file_path)
    else:
        print("❌ Format non supporté. Seuls CSV et Excel sont acceptés.")
        return

    df.columns = [c.lower() for c in df.columns]  # normalisation des colonnes

    engine = create_engine(DATABASE_URL)
    df.to_sql("raw_data", engine, if_exists="replace", index=False)
    print(f"✅ Fichier {file_path} chargé dans PostgreSQL (table raw_data)")

if __name__ == "__main__":
    # Exemple : ingestion automatique depuis le dossier data
    ingest("data/sample.csv")
    ingest("data/sample.xlsx")
