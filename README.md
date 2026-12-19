# Login Anomaly Detection Dashboard

A Python-based project for analysing login activity, identifying unusual patterns and monitoring potential security risks through an interactive dashboard.

## Features

- Generates simulated login records for monitoring.
- Analyses login activity based on login time, failed attempts and country.
- Uses K-Means clustering to group login patterns.
- Explores Isolation Forest for anomaly detection.
- Calculates risk indicators based on login behaviour.
- Displays login statistics and visualizations using Plotly.
- Records security alerts when predefined risk thresholds are exceeded.

## Technologies

- Python
- Pandas and NumPy
- Scikit-learn
- K-Means Clustering
- Isolation Forest
- Streamlit
- Plotly
- Jupyter Notebook

## Project Structure

- `security_dashboard.py` – Interactive Streamlit dashboard.
- `data_stream_simulator.py` – Generates simulated login records.
- `Untitled.ipynb` – Anomaly detection experiments.
- `Model Evaluation.ipynb` – Model evaluation and analysis.
- `login_data_large.csv` – Login dataset.
- `security_alerts.log` – Security alert records.
- `anomaly_dashboard.html` – Standalone interactive dashboard.

## Getting Started

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Anomaly-detection
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install pandas numpy scikit-learn streamlit plotly matplotlib seaborn jupyter pycountry
```

### 4. Start the dashboard

```bash
streamlit run security_dashboard.py
```

### 5. Start the login data simulator

Open another terminal and run:

```bash
python data_stream_simulator.py
```

Open the dashboard at `http://localhost:8501`.

## Data

The project uses simulated login records rather than real user authentication data. The records are stored in CSV files and used for analysis and visualization.

## Machine Learning

K-Means clustering is used in the dashboard to group login patterns. Isolation Forest and other anomaly detection methods are explored separately in Jupyter Notebook.

## Purpose

This project explores machine learning-based anomaly detection, login behaviour analysis and interactive security monitoring using Python.
