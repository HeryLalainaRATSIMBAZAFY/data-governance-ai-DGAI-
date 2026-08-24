import streamlit as st
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from sqlalchemy import create_engine, inspect
from src.config import DATABASE_URL, OLLAMA_PATH
import subprocess
import json
from src.auth import authenticate_user
from src.dedupe import deduplicate_dataframe
from sqlalchemy import text
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

# ------------------- CONFIG PAGE -------------------
st.set_page_config(page_title="AI Data Governance", layout="wide")
engine = create_engine(DATABASE_URL)

# ------------------- LOGIN -------------------
def login_page():
    st.title("🔐 Connexion")

    username = st.text_input("Nom d'utilisateur")
    password = st.text_input("Mot de passe", type="password")

    if st.button("Se connecter"):
        user = authenticate_user(username, password)
        if user:
            st.session_state.logged_in = True
            st.session_state.username = user.username
            st.session_state.email = getattr(user, "email", "")
            st.rerun()
        else:
            st.error("❌ Identifiants incorrects")

# ------------------- DASHBOARD -------------------
def dashboard():
    # Sidebar
    st.sidebar.title("📊 Menu")
    st.sidebar.success(f"👤 {st.session_state.username}")
    st.sidebar.caption(f"📧 {st.session_state.get('email', '')}")

    if st.sidebar.button("🚪 Se déconnecter"):
        st.session_state.logged_in = False
        st.rerun()

    st.title("🧠 AI Data Governance Dashboard")

    # -------- Upload CSV/Excel --------
    uploaded_file = st.file_uploader("📁 Importer CSV ou Excel", type=["csv", "xls", "xlsx"])

    if uploaded_file:
        ext = uploaded_file.name.split(".")[-1].lower()
        df = pd.read_csv(uploaded_file) if ext == "csv" else pd.read_excel(uploaded_file)
        df.columns = [c.lower().strip() for c in df.columns]

        # Sauvegarde raw_data
        df.to_sql("raw_data", engine, if_exists="replace", index=False)
        st.success(f"✅ {uploaded_file.name} chargé dans raw_data")
        st.dataframe(df)

        # ---------------- Déduplication automatique ----------------
        df_deduped = deduplicate_dataframe(df)
        df_deduped.to_sql("raw_data_deduped", engine, if_exists="replace", index=False)
        st.info(f"✅ Données dédupliquées ({len(df_deduped)} lignes) stockées dans raw_data_deduped")

    # -------- Voir données dédupliquées --------
    if st.button("🔍 Voir données dédupliquées"):
        inspector = inspect(engine)
        if "raw_data_deduped" not in inspector.get_table_names():
            st.warning("⚠️ Table raw_data_deduped inexistante")
        else:
            df_deduped = pd.read_sql_table("raw_data_deduped", engine)
            st.dataframe(df_deduped)

    # -------- Rapport IA --------
    # -------- Rapport IA --------
    if st.button("🧠 Générer rapport technique par IA"):
        with st.spinner("Analyse IA en cours..."):
            try:
                inspector = inspect(engine)
                if "raw_data_deduped" not in inspector.get_table_names():
                    st.warning("⚠️ Table raw_data_deduped inexistante")
                else:
                    # Charger les données dédupliquées
                    df_deduped = pd.read_sql_table("raw_data_deduped", engine)

                    # --- Calcul métriques techniques ---
                    rows_total = len(df_deduped)
                    cols = df_deduped.columns.tolist()

                    missing_count = df_deduped.isnull().sum()
                    missing_percent = (missing_count / rows_total * 100).round(2)

                    duplicates_clusters = (
                        df_deduped['duplicate_cluster'].nunique()
                        if 'duplicate_cluster' in df_deduped.columns else 0
                    )

                    duplicates_percent = round(
                        (df_deduped.duplicated().sum() / rows_total * 100), 2
                    )

                    # --- Table statistiques numériques lisibles ---
                    numeric_summary = df_deduped.describe(include='number').round(2)
                    numeric_table_md = numeric_summary.to_markdown()

                    # --- Affichage des tableaux directement dans Streamlit ---
                    st.subheader("📈 Statistiques numériques")
                    st.dataframe(numeric_summary)

                    st.subheader("🧮 Valeurs manquantes (%)")
                    st.dataframe(missing_percent.reset_index().rename(
                        columns={"index": "Colonne", 0: "Pourcentage de valeurs manquantes"}
                    ))

                    # --- Prompt Ollama FORCÉ EN FRANÇAIS ---
                    prompt = f"""
    Tu es un expert en data engineering.

    Génère un rapport technique et chiffré.

    ### Résumé technique :
    - Nombre de lignes : {rows_total}
    - Colonnes : {cols}
    - Pourcentage de données manquantes : {missing_percent.to_dict()}
    - Clusters de doublons : {duplicates_clusters}
    - Pourcentage de doublons : {duplicates_percent} %

    ### Statistiques numériques (format tableau) :
    {numeric_table_md}

    """

                    ollama_path = OLLAMA_PATH or "ollama"

                    result = subprocess.run(
                        [ollama_path, "run", "llama2"],
                        input=prompt.encode("utf-8"),
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        timeout=600
                    )

                    if result.returncode != 0:
                        st.error("❌ Erreur lors de l’appel à Ollama")
                        st.code(result.stderr.decode("utf-8"))
                    else:
                        report_text = result.stdout.decode("utf-8")

                        # --- Affichage PROPRE du rapport ---
                        st.subheader("📊 Rapport IA Technique")
                        st.markdown(report_text)

                        # --- Génération du résumé ---
                        summary_text = f"""
                        Rapport IA - Résumé Technique

                        Lignes analysées : {rows_total}
                        Colonnes : {', '.join(cols)}
                        Clusters de doublons : {duplicates_clusters}
                        Pourcentage de doublons : {duplicates_percent} %
                        """

                        # --- Préparer le PDF en mémoire ---
                        buffer = BytesIO()
                        pdf = SimpleDocTemplate(buffer, pagesize=A4)
                        styles = getSampleStyleSheet()

                        elements = []
                        elements.append(Paragraph("Rapport IA – Résumé", styles['Title']))
                        elements.append(Spacer(1, 20))

                        for line in summary_text.split("\n"):
                            elements.append(Paragraph(line, styles['BodyText']))

                        pdf.build(elements)

                        # --- Bouton de téléchargement ---
                        st.download_button(
                            label="📥 Télécharger le résumé en PDF",
                            data=buffer.getvalue(),
                            file_name="rapport_ia_resume.pdf",
                            mime="application/pdf"
                        )

                        # --- Sauvegarde en base ---
                        if st.session_state.get("logged_in", False):
                            with engine.begin() as conn:
                                conn.execute(
                                    text("""
                                        INSERT INTO reports_history
                                        (username, report_text, rows_analyzed, duplicates_clusters)
                                        VALUES (:u, :rpt, :n, :dup)
                                    """),
                                    {
                                        "u": st.session_state.username,
                                        "rpt": report_text,
                                        "n": rows_total,
                                        "dup": duplicates_clusters
                                    }
                                )

            except Exception as e:
                st.error(f"❌ Erreur : {e}")


# ------------------- ROUTER -------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    dashboard()
else:
    login_page()
