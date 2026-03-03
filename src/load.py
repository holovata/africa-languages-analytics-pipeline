import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv


def get_db_engine():
    """
    Reads credentials from .env and creates a SQLAlchemy engine.
    """
    load_dotenv()

    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    db = os.getenv("POSTGRES_DB")
    port = os.getenv("DB_PORT", "5432")

    conn_url = f"postgresql+psycopg://{user}:{password}@localhost:{port}/{db}"
    engine = create_engine(conn_url)
    return engine


def load_data_to_staging(engine, df: pd.DataFrame):
    """
    Loads the cleaned dataframe into a temporary staging table in the database.
    """
    print("--- Loading data into staging table ---")
    # 'replace' will drop the table if it exists and recreate it
    df.to_sql('staging_languages', engine, if_exists='replace', index=False)
    print("Staging load complete.")


def distribute_data_with_sql(engine):
    """
    Executes SQL commands to move data from the staging table
    into the normalized relational tables.
    """
    print("--- Distributing data into normalized tables ---")

    sql_queries = [
        # 1. Insert unique countries
        """
        INSERT INTO countries (country_name)
        SELECT DISTINCT country FROM staging_languages
        ON CONFLICT (country_name) DO NOTHING;
        """,

        # 2. Insert unique language families
        """
        INSERT INTO language_families (family_name)
        SELECT DISTINCT family FROM staging_languages
        ON CONFLICT (family_name) DO NOTHING;
        """,

        # 3. Insert unique languages and link to family_id
        """
        INSERT INTO languages (language_name, native_speakers, family_id)
        SELECT DISTINCT 
            s.language, 
            s.native_speakers, 
            f.family_id
        FROM staging_languages s
        JOIN language_families f ON s.family = f.family_name
        ON CONFLICT (language_name) DO NOTHING;
        """,

        # 4. Populate the mapping table
        """
        INSERT INTO language_country_map (language_id, country_id)
        SELECT DISTINCT 
            l.language_id, 
            c.country_id
        FROM staging_languages s
        JOIN languages l ON s.language = l.language_name
        JOIN countries c ON s.country = c.country_name
        ON CONFLICT (language_id, country_id) DO NOTHING;
        """
    ]

    with engine.begin() as conn:
        for query in sql_queries:
            conn.execute(text(query))

    print("Data successfully distributed into relational schema.")


if __name__ == "__main__":
    clean_csv_path = "../data/clean_languages.csv"
    df = pd.read_csv(clean_csv_path)

    engine = get_db_engine()
    load_data_to_staging(engine, df)
    distribute_data_with_sql(engine)