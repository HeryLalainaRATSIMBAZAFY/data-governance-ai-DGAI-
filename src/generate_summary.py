import pandas as pd
from sqlalchemy import create_engine
from src.config import DATABASE_URL


def get_summary(engine=None):
    """Génère et retourne un résumé statistique à partir de la table raw_data_deduped.

    Returns a dict summary.
    """
    if engine is None:
        engine = create_engine(DATABASE_URL)

    df = pd.read_sql_table("raw_data_deduped", engine)

    summary = {
        "rows_total": len(df),
        "columns": df.columns.tolist(),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicates_clusters": df['duplicate_cluster'].nunique() if 'duplicate_cluster' in df.columns else 0
    }

    return summary


if __name__ == "__main__":
    s = get_summary()
    print(s)
