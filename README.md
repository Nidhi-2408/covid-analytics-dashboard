# COVID-19 ETL Pipeline

An ETL (Extract, Transform, Load) pipeline and interactive dashboard for tracking global COVID-19 statistics.

## Why we need ETL?
In today's world, data is produced through many APIs, databases, sensors,IoT devices and many others - this data is often incomplete, inconsistent,unstructured and raw.
ETL is one of the ways that transforms this raw data into a clean, structured, and reliable format that businesses/organizations can use to make informed decisions.
Without ETL, data remains unreliable, and essentially useless for meaningful analysis. It ensures data quality, enables historical tracking, and provides a single source of truth that powers everything from real-time dashboards to machine learning models.


## So what exactly is ETL?

ETL (Extract, Transform, Load) is a data pipeline that consists of:

- **Extract**: Collecting data from source systems (APIs, databases, files ,sensors etc)
- **Transform**: Converting data into a suitable format - cleaning data, handling NULLs and duplicates and validating schemas.
- **Load**: Storing the transformed and processed data into a target system for analysis. Could be loaded in any database or even an S3 bucket.

## Project Overview

This project demonstrates a complete ETL workflow by:
1. Extracting COVID-19 data from the disease.sh API.
2. Transforming raw data into structured format.
3. Loading processed data into a SQLite database.
4. Visualizing results through an interactive Streamlit dashboard.

This isn't an automated scheduled workflow as cases have significantly reduced over the years. This project gives a basic understanding of what and how an ETL pipeline works.

## Features

- 🔄 ETL pipeline
- 📊 Data visualization
- 🌍 Interactive world map
- ✅ Data quality validation
- 🧪 Comprehensive test coverage

## Tech Stack

- Python 3.8+
- Streamlit
- SQLite
- Pandas
- Plotly
- Pytest

## Installation

```bash
# Clone repository
git clone https://github.com/Nidhi-2408/covid-analytics-dashboard.git
cd covid-analytics-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

1. Run ETL pipeline:
```bash
python scripts/run_etl.py
```

2. Launch dashboard:
```bash
streamlit run app/dashboard.py
```

## Project Structure

```
covid-variant-tracker/
├── app/
│   ├── dashboard.py      # Streamlit interface
│   ├── etl_pipeline.py   # ETL logic
│   └── utils.py         # Helper functions
├── data/                # Database storage
├── scripts/             # Utility scripts
├── tests/              # Unit tests
└── requirements.txt    # Dependencies
```
