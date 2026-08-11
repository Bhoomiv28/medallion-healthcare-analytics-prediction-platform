# 🏥 Medallion Based Healthcare Analytics & Prediction Platform

An end-to-end healthcare data engineering and machine learning platform designed to process patient vital signs, identify high-risk records, and predict patient deterioration.

## 🚀 Overview

The project follows **Medallion Architecture (Bronze → Silver → Gold)** and combines batch processing, Kafka-based streaming, machine learning, and an interactive Streamlit dashboard.

### Key Features

* 🥉 **Bronze Layer** – Raw healthcare data ingestion
* 🥈 **Silver Layer** – Data cleaning and transformation using Python/PySpark
* 🥇 **Gold Layer** – KPIs, risk analysis, clinical alerts, and analytics
* ⚡ **Kafka** – Real-time producer, consumer, and Spark streaming components
* 🤖 **Machine Learning** – Random Forest model for deterioration prediction
* 📊 **Risk Classification** – LOW / MEDIUM / HIGH risk
* 🖥️ **Streamlit Dashboard** – Interactive healthcare analytics
* 🔄 **Automated Pipeline** – Complete workflow using `run_pipeline.py`

## 🧠 Machine Learning

The Random Forest model uses patient vitals and clinical features such as:

`heart_rate`, `spo2_pct`, `respiratory_rate`, `blood_pressure`, `lactate`, `creatinine`, `crp_level`, `sepsis_risk_score`, age, and comorbidity information.

### Results

* **Records:** 417,866
* **Training Records:** 334,292
* **Testing Records:** 83,574
* **Accuracy:** **90.75%**
* **Positive-class Recall:** **81%**

## 📊 Current Risk Predictions

| Risk Level | Records |
| ---------- | ------: |
| 🟢 LOW     | 306,815 |
| 🟠 MEDIUM  |  72,152 |
| 🔴 HIGH    |  38,899 |

## 🛠️ Tech Stack

**Python • PySpark • Apache Kafka • Pandas • Scikit-learn • Random Forest • Streamlit • Plotly • SQL • Git/GitHub**

## 📁 Project Structure

```text
healthcare_analytics_platform/
│
├── data/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── src/
│   ├── bronze_ingestion.py
│   ├── silver_transformation.py
│   ├── gold_transformation.py
│   ├── prediction_model.py
│   ├── ml_prediction.py
│   ├── kafka_producer.py
│   ├── kafka_consumer.py
│   └── kafka_spark_stream.py
│
├── models/
├── dashboard/
│   └── app.py
│
├── run_pipeline.py
├── requirements.txt
└── README.md
```

## ▶️ Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the complete pipeline:

```bash
python run_pipeline.py
```

Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

## ☁️ Future Cloud Deployment

The architecture can be extended to **Azure Data Factory, ADLS, Databricks, and Delta Lake** for production-scale cloud deployment.

> ⚠️ This project is an educational analytics and prediction demonstration and is not a clinical diagnostic system.
