import pandas as pd
import re
from src import extract


def clean_languages_data(df_languages: pd.DataFrame, african_countries: list) -> pd.DataFrame:
    """
    Cleans raw language data: extracts numeric speaker counts,
    normalizes language families, and explodes country lists into individual rows.
    """
    print("--- Starting Data Transformation ---")
    df_languages.columns = ['language', 'family', 'native_speakers', 'speakers_world', 'country']
    df_languages = df_languages.drop('speakers_world', axis=1)
    df = df_languages.copy()

    # 1. Clean "family" column: remove everything in parentheses at the end
    # Ex: "Afroasiatic (Semitic)" -> "Afroasiatic"
    df['family'] = df['family'].astype(str).str.replace(r'\s*\(.*?\)', '', regex=True).str.strip()

    # 2. Clean "native_speakers" column
    # Remove commas (Ex: "15,000,000" -> "15000000")
    df['native_speakers'] = df['native_speakers'].astype(str).str.replace(',', '', regex=False)
    # Extract the first sequence of digits (ignores citations (Ex: "[3]") or text)
    df['native_speakers'] = df['native_speakers'].str.extract(r'(\d+)')
    # Convert to numeric, turning non-digit strings into NaN
    df['native_speakers'] = pd.to_numeric(df['native_speakers'], errors='coerce')

    # 3. Normalize countries
    # Sort countries by length (desc) to match "South Africa" before "South" or "Africa"
    sorted_countries = sorted(african_countries, key=len, reverse=True)

    # Create a Regex pattern (result is "South Africa|Ivory Coast|Algeria|...")
    country_pattern = '|'.join([re.escape(c) for c in sorted_countries])

    def find_countries(text):
        if pd.isna(text):
            return []
        # Find all occurrences of valid country names within the text
        return list(set(re.findall(country_pattern, str(text))))

    df['country'] = df['country'].apply(find_countries)
    # Explode the lists into separate rows
    df = df.explode('country')

    # 4. Final Cleanup
    # Drop rows where country matching failed or speaker count is missing
    df = df.dropna(subset=['country', 'native_speakers'])

    # Convert speaker counts to integers
    df['native_speakers'] = df['native_speakers'].astype(int)

    print(f"Transformation complete. Total rows generated: {len(df)}")
    return df


if __name__ == "__main__":
    print("--- Loading Data for Transformation ---")
    countries_list = extract.fetch_african_countries()

    raw_csv_path = "../data/raw_languages.csv"
    clean_csv_path = "../data/clean_languages.csv"

    try:
        raw_df = pd.read_csv(raw_csv_path)
        cleaned_df = clean_languages_data(raw_df, countries_list)

        print("\nTop 10 rows of cleaned data:")
        print(cleaned_df.head(10))

        cleaned_df.to_csv(clean_csv_path, index=False)
        print(f"\nCleaned data saved to {clean_csv_path}.")

    except FileNotFoundError:
        print(f"Error: {raw_csv_path} not found. Please run extract.py first.")