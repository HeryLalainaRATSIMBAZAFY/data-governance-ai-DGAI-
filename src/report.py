import pandas as pd

from sqlalchemy import create_engine
from src.config import DATABASE_URL

engine = create_engine(DATABASE_URL)

def generate_report():
    df = pd.read_sql_table("raw_data", engine)
    report = df.describe(include='all')
    report.to_csv("data/quality_report.csv")
    print("✅ Rapport de qualité généré dans data/quality_report.csv")

if __name__ == "__main__":
    generate_report()
