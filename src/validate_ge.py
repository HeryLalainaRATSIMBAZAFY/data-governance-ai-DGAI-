import great_expectations as ge
import pandas as pd
from sqlalchemy import create_engine, text
from src.config import DATABASE_URL

def validate():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql_table("raw_data", engine)
    gdf = ge.from_pandas(df)

    # Vérifier que la table contient au moins une ligne
    gdf.expect_table_row_count_to_be_between(min_value=1)

    # Vérifier que toutes les colonnes ne contiennent pas de null
    for col in df.columns:
        gdf.expect_column_values_to_not_be_null(col)

    result = gdf.validate()
    print(result)

if __name__ == "__main__":
    validate()
