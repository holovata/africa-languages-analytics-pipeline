# 🌍 African Languages: Data Engineering & Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)

## 📌 Project Overview
An end-to-end data engineering and business intelligence project analyzing the linguistic diversity of the African continent (covering over 2,000 languages). 

**Inspiration:** The core idea for this analysis was inspired by the [TidyTuesday project (2026-01-13 dataset)](https://github.com/rfordatascience/tidytuesday/blob/main/data/2026/2026-01-13/readme.md). However, instead of using the provided clean datasets, I built a custom ETL/ELT pipeline from scratch to extract the data directly from Wikipedia and Worldometers, process it via Python, load it into a local PostgreSQL instance, and serve it through an interactive dashboard.

## 📊 Dashboard Preview
![afrika_languages_visualization.jpg](afrika_languages_visualization.jpg)

## 🏗️ Architecture & Workflow

### 1. Extract (`src/extract.py`)
* Scrapes unstructured HTML tables from Wikipedia and external linguistic sources. 
* Implements custom headers to respect robots policies. 
* Saves raw data locally to `data/raw_languages.csv` to avoid redundant API/web calls.

### 2. Transform (`src/transform.py`)
* Cleans the raw text data using Pandas and Regular Expressions (RegEx).
* Normalizes language families and extracts clean integer values for native speakers.
* Explodes grouped countries into individual rows to prepare for relational modeling.
* Saves the processed data to `data/clean_languages.csv`.

### 3. Load (`src/load.py` & `sql/init.sql`)
* Spins up a PostgreSQL 16 database using **Docker**.
* securely loads the cleaned CSV data into staging tables using `SQLAlchemy` and environment variables.
* Distributes the staging data into a normalized Star/Snowflake schema (handling the Many-to-Many relationship between Languages and Countries).

### 4. Data Marts (`src/create_views.py`)
* Executes complex SQL `VIEW`s to optimize Power BI performance:
  * Uses Window Functions (`RANK()`) for country stats.
  * Uses `STRING_AGG()` and `HAVING COUNT > 1` to identify cross-border languages.
  * Creates a flattened view designed specifically to prevent data duplication (fan-out) in BI hierarchical visuals.

### 5. BI & Analytics (Power BI)
* **Data Modeling:** Established bi-directional cross-filtering (`Both`) to ensure seamless interactivity.
* **DAX Measures:** Built dynamic KPI cards and context-aware visual titles.
* **UI/UX:** Designed a dark-themed "Modern Savanna" interface featuring a dynamic Decomposition Tree and interactive maps.

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/holovata/africa-languages-analytics-pipeline.git
   cd african-languages-analysis
    ```

2. **Start the Database:**
Make sure you have Docker installed and running.
    ```bash
    docker-compose up -d
    ```

3. **Set up Environment:**
Create a `.env` file in the root directory with your PostgreSQL credentials:
    ```env
    POSTGRES_USER=africa_db_admin
    POSTGRES_PASSWORD=africa_secure_password
    POSTGRES_DB=africa_languages
    DB_PORT=5433
    ```

4. **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```


5. **Run the Data Pipeline (in order):**
    ```bash
    python src/extract.py
    python src/transform.py
    python src/load.py
    python src/create_views.py
    ```

6. **Explore the Dashboard:**
* Open `afrika_languages_visualization.pbix` in Power BI Desktop.
* Click **Transform Data** -> **Data source settings** to update the credentials for your local PostgreSQL instance.
* Hit **Refresh** to see the live data.

