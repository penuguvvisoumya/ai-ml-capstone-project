# AI/ML Capstone Project

This project contains three connected modules developed as part of the AI/ML certificate program.

The project covers data collection and cleaning, SQL and pandas analysis, exploratory data analysis, machine learning, and a Retrieval-Augmented Generation (RAG) support assistant.

## Repository Structure

```text
ai-ml-capstone-project/
│
├── data_pipeline/
│   ├── scrape_books.py
│   ├── clean_books.py
│   ├── create_database.py
│   ├── verify_database.py
│   ├── sql_queries.py
│   ├── compare_sql_pandas.py
│   └── output/
│
├── analytics/
│   ├── 01_eda.py
│   ├── 02_clean.py
│   ├── 03_eda_distributions.py
│   ├── 04_survival_analysis.py
│   ├── 05_correlation.py
│   ├── 06_multivariate_charts.py
│   ├── 07_standardization.py
│   ├── 08_train_test_split.py
│   ├── 09_preprocessing.py
│   ├── 10_logistic_regression.py
│   ├── 11_decision_tree.py
│   ├── 12_random_forest.py
│   ├── 13_class_imbalance.py
│   ├── 14_random_forest_gridsearch.py
│   ├── 15_model_comparison.py
│   ├── 16_fare_regression.py
│   ├── 17_save_best_pipeline.py
│   ├── ANALYSIS_NOTES.md
│   └── plots/
│
├── support_assistant/
│   ├── docs/
│   ├── chroma_db/
│   ├── ingest.py
│   ├── retriever.py
│   ├── prompts.py
│   ├── state.py
│   ├── nodes.py
│   ├── graph.py
│   ├── models.py
│   ├── llm.py
│   ├── config.py
│   ├── main.py
│   └── README.md
│
├── Dockerfile
├── .dockerignore
└── requirements.txt
```

## Module 1: Data Pipeline

The first module builds a small data pipeline using book data.

The pipeline:

1. Scrapes book information using `requests` and `BeautifulSoup`.
2. Collects 100 books from the first five pages.
3. Cleans and validates the scraped data using pandas.
4. Converts GBP prices to INR.
5. Creates a SQLite database with books and categories.
6. Runs SQL queries using filtering, sorting, aggregation-related operations, `DISTINCT`, `BETWEEN`, and joins.
7. Reproduces selected SQL results using pandas and compares the results.

The cleaned dataset contains 100 books and includes fields such as title, price, rating, availability, stock status, category, and price in INR.

## Module 2: Titanic Analytics and Machine Learning

The second module performs exploratory data analysis and builds machine learning models using the Titanic dataset.

The analysis includes:

* Data cleaning and missing-value handling
* Descriptive statistics
* Distribution analysis
* Survival analysis
* Correlation analysis
* Standardization
* Train/test splitting
* Numerical and categorical preprocessing
* Logistic Regression
* Decision Tree
* Random Forest
* Class imbalance experiments
* Random Forest hyperparameter tuning using GridSearchCV
* Model comparison
* Fare regression
* Saving the final classification pipeline

The final classification pipeline is saved as:

`analytics/best_titanic_pipeline.joblib`

Detailed interpretations and observations are documented in:

`analytics/ANALYSIS_NOTES.md`

## Module 3: Support Assistant

The third module implements a small Retrieval-Augmented Generation support assistant for Zepto policy questions.

The pipeline is:

```text
Policy Documents
      ↓
Sentence Embeddings
      ↓
ChromaDB
      ↓
Query Retrieval
      ↓
LangGraph
      ↓
Answer
```

The eight policy documents are stored in:

`support_assistant/docs/`

Embeddings are generated locally using:

`all-MiniLM-L6-v2`

The embeddings are stored in a persistent ChromaDB collection.

The LangGraph workflow contains three main nodes:

* `classify_intent`
* `retrieve_and_answer`
* `direct_answer`

The application supports a deterministic `MOCK_LLM` mode for the graded baseline and an optional Groq-based LLM mode.

The API is exposed through FastAPI at:

`POST /ask`

Detailed setup instructions, architecture, and test results are documented in:

`support_assistant/README.md`

## Setup

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

The project uses Python 3.13 during development.

## Running Module 1

From the project root:

```powershell
python data_pipeline\scrape_books.py
python data_pipeline\clean_books.py
python data_pipeline\create_database.py
python data_pipeline\verify_database.py
python data_pipeline\sql_queries.py
python data_pipeline\compare_sql_pandas.py
```

The generated data and query results are stored under the relevant `data_pipeline/output/` directory.

## Running Module 2

From the project root, run the scripts in sequence:

```powershell
python analytics\01_eda.py
python analytics\02_clean.py
python analytics\03_eda_distributions.py
python analytics\04_survival_analysis.py
python analytics\05_correlation.py
python analytics\06_multivariate_charts.py
python analytics\07_standardization.py
python analytics\08_train_test_split.py
python analytics\09_preprocessing.py
python analytics\10_logistic_regression.py
python analytics\11_decision_tree.py
python analytics\12_random_forest.py
python analytics\13_class_imbalance.py
python analytics\14_random_forest_gridsearch.py
python analytics\15_model_comparison.py
python analytics\16_fare_regression.py
python analytics\17_save_best_pipeline.py
```

The analysis plots are saved in:

`analytics/plots/`

The written interpretation is in:

`analytics/ANALYSIS_NOTES.md`

## Running Module 3

First create the local ChromaDB collection:

```powershell
python -m support_assistant.ingest
```

Then start the FastAPI application:

```powershell
uvicorn support_assistant.main:app --host 0.0.0.0 --port 7860
```

The interactive API documentation is available at:

`http://127.0.0.1:7860/docs`

The default mode is `MOCK_LLM=1`, so an external LLM API key is not required for the graded baseline.

## Docker

Build the image:

```powershell
docker build -t zepto-support-assistant .
```

Run the container:

```powershell
docker run -d --name zepto-support -p 127.0.0.1:7860:7860 zepto-support-assistant
```

The FastAPI documentation can then be accessed at:

`http://127.0.0.1:7860/docs`

The Docker image and running container were tested locally with both policy and general questions.

## Design Decisions

### Local embeddings

The support assistant uses `all-MiniLM-L6-v2` locally so that the required embedding process does not depend on a paid embedding API.

### ChromaDB

ChromaDB provides persistent local storage and similarity-based retrieval for the policy documents.

### LangGraph

LangGraph is used to represent the assistant as a small state-based workflow. The intent classification node determines whether the request should use retrieval or the direct-answer path.

### MOCK_LLM

The deterministic mock mode is the default so that the graded baseline does not require network access or an API key.

The optional real LLM path can be enabled with:

```text
MOCK_LLM=0
```

### Pydantic validation

The final API response is validated using a Pydantic model containing:

* `answer`
* `sources`
* `confidence`

The confidence value is constrained to the range 0 to 1.

## Testing Summary

The project was tested at the individual module level and at the API/container level.

Module 1 was verified using the generated CSV files, SQLite database, SQL query results, and SQL/pandas comparison.

Module 2 was verified through the generated analysis outputs, model metrics, plots, and saved classification pipeline.

Module 3 was tested using:

* ChromaDB retrieval
* LangGraph policy routing
* LangGraph general-question routing
* Pydantic response validation
* FastAPI `/ask`
* Docker image build
* Docker container startup
* Policy-question API call
* General-question API call

The detailed Module 3 results are available in:

`support_assistant/README.md`

## Project Status

The three capstone modules have been implemented and tested locally.

Module 1 covers web scraping, data cleaning, SQLite database creation, SQL queries, and SQL/Pandas comparison.

Module 2 covers exploratory data analysis, preprocessing, classification models, class imbalance, hyperparameter tuning, model comparison, and fare regression.

Module 3 covers local embeddings, ChromaDB retrieval, LangGraph routing, structured responses, FastAPI, and Docker.

The default support assistant mode uses MOCK_LLM=1 so the application can be tested without an API key or network access.
