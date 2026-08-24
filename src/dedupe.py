import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import DBSCAN


def deduplicate_dataframe(df, eps=0.3):
    """
    Déduplication intelligente basée sur le contenu textuel des colonnes.

    Parameters:
        df (pd.DataFrame): DataFrame à dédupliquer
        eps (float): Paramètre DBSCAN pour sensibilité à la similarité

    Returns:
        pd.DataFrame: DataFrame dédupliqué avec colonne 'duplicate_cluster'
    """
    df = df.copy()

    # Sélection des colonnes texte
    cols_to_check = df.select_dtypes(include='object').columns.tolist()
    if not cols_to_check:
        cols_to_check = df.columns.tolist()

    # Créer un vecteur texte combiné par ligne
    text = df[cols_to_check].astype(str).agg(' '.join, axis=1)

    # Vectorisation TF-IDF
    vec = TfidfVectorizer().fit_transform(text)

    # Clustering DBSCAN basé sur similarité cosinus
    model = DBSCAN(eps=eps, metric='cosine')
    clusters = model.fit_predict(vec.toarray())

    # Ajouter colonne duplicate_cluster
    df['duplicate_cluster'] = clusters

    # Supprimer doublons exacts pour stockage
    df_deduped = df.drop_duplicates(subset=cols_to_check, keep='first')

    return df_deduped
