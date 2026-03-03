import os
import urllib.parse
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

def get_db_engine():
    """
    Reads credentials from .env and creates a SQLAlchemy engine using psycopg 3.
    """
    load_dotenv()

    user = os.getenv("POSTGRES_USER")
    raw_password = os.getenv("POSTGRES_PASSWORD")
    db = os.getenv("POSTGRES_DB")
    port = os.getenv("DB_PORT", "5433")

    safe_password = urllib.parse.quote_plus(raw_password)

    conn_url = f"postgresql+psycopg://{user}:{safe_password}@localhost:{port}/{db}"
    engine = create_engine(conn_url)
    return engine

def create_views(engine):
    """
    Executes SQL commands to create analytical views (Data Marts) in the database.
    """
    print("--- Starting creation of analytical views ---")

    sql_queries = [
        # 1. Country stats with ranking
        """
        CREATE OR REPLACE VIEW vw_country_stats AS
        SELECT 
            c.country_name,
            COUNT(l.language_name) AS total_languages,
            SUM(l.native_speakers) AS total_native_speakers,
            RANK() OVER (
                ORDER BY COUNT(l.language_name) DESC
            ) AS country_rank
        FROM language_country_map lcm
        JOIN countries c ON c.country_id = lcm.country_id
        JOIN languages l ON l.language_id = lcm.language_id
        GROUP BY c.country_name;
        """,

        # 2. Cross-border languages
        """
        CREATE OR REPLACE VIEW vw_cross_border_languages AS
        SELECT 
            l.language_name,
            STRING_AGG(c.country_name, ', ' ORDER BY c.country_name) AS spoken_in_countries,
            COUNT(c.country_name) AS countries_count
        FROM language_country_map lcm
        JOIN countries c ON c.country_id = lcm.country_id
        JOIN languages l ON l.language_id = lcm.language_id
        GROUP BY l.language_name
        HAVING COUNT(c.country_name) > 1;
        """,

        # 3. Language families density
        """
        CREATE OR REPLACE VIEW vw_family_density AS
        WITH family_density AS (
            SELECT
                f.family_name,
                SUM(l.native_speakers) AS total_speakers
            FROM languages l
            JOIN language_families f ON f.family_id = l.family_id
            GROUP BY f.family_name
        ),
        TotalAfricaSpeakers AS (
            SELECT SUM(native_speakers) AS grand_total
            FROM languages
        )
        SELECT 
            fd.family_name,
            fd.total_speakers,
            ROUND((fd.total_speakers * 100.0 / NULLIF(tas.grand_total, 0)), 2) AS percentage_of_total
        FROM family_density fd
        CROSS JOIN TotalAfricaSpeakers tas
        ORDER BY fd.total_speakers DESC;
        """,
        
        # 4. Base for Decomposition Tree
        """
        CREATE OR REPLACE VIEW vw_decomposition_tree_base AS
        SELECT 
            f.family_name,
            l.language_name,
            l.native_speakers
        FROM languages l
        JOIN language_families f ON f.family_id = l.family_id;
        """
    ]

    with engine.begin() as conn:
        for query in sql_queries:
            conn.execute(text(query))

    print("Analytical views successfully created!")

if __name__ == "__main__":
    engine = get_db_engine()
    create_views(engine)