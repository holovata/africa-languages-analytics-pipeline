import pandas as pd
import requests
import io
import time
import os


# For Wiki robot policy
HEADERS = {
    "User-Agent": "AfricaDataProject/1.0 (contact: your_email@example.com) Python/3.12"
}


def fetch_african_countries() -> list:
    """
    Scrapes the list of African countries from Worldometers.
    """
    url = 'https://www.worldometers.info/geography/how-many-countries-in-africa/'

    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()

        tables = pd.read_html(io.StringIO(response.text))
        df_countries = tables[0]

        countries_list = df_countries['Country'].tolist()
        countries_list.extend(['Ivory Coast', 'Cape Verde'])

        print(f"Successfully collected {len(countries_list)} African countries.")
        return countries_list
    except Exception as e:
        print(f"Error fetching countries: {e}")
        return []


def fetch_wikipedia_languages() -> pd.DataFrame:
    """
        Scrapes the 'Number of speakers of prominent languages within Africa' table from Wikipedia.
    """
    cache_file = "../data/raw_languages.csv"

    # If we already have the data, don't hit the server again
    if os.path.exists(cache_file):
        print("Loading data from local cache...")
        return pd.read_csv(cache_file)

    url = "https://en.wikipedia.org/wiki/Languages_of_Africa"

    try:
        # Add a small delay before the request
        time.sleep(2)

        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()

        tables = pd.read_html(io.StringIO(response.text), match="Native speakers within Africa")
        df_languages = tables[0]

        # Save to cache
        df_languages.to_csv(cache_file, index=False)
        print(f"Successfully collected and cached {len(df_languages)} languages.")
        return df_languages

    except Exception as e:
        print(f"Error fetching languages: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    print("--- Starting Data Extraction ---")

    african_countries = fetch_african_countries()
    raw_data = fetch_wikipedia_languages()

    if not raw_data.empty:
        print("\nHead of the list of countries:")
        print(african_countries[:7])

        print("\nPreview of raw language data:")
        print(raw_data.head())