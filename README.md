# CardioCare Navigator - Heart Disease Risk Prediction

**Submitted By:** Areesha Ashfaq (BSAI-3C)  
**Submitted To:** Izza Yaqoob  
**Course:** Programming for AI — Theory Assignment #2  

---

## 1. Project Overview
**CardioCare Navigator** is an interactive machine learning web dashboard developed using **Python**, **Streamlit**, and **SQLite**. It is designed to identify individuals at elevated risk of cardiovascular disease for early medical screening using clinical indicators such as blood pressure, cholesterol, chest pain type, fasting blood sugar, and maximum heart rate.

---

## 2. Dataset Information
- **Dataset:** Heart Disease Dataset
- **Source:** UCI Machine Learning Repository
- **Problem Type:** Machine Learning Classification

---

## 3. Features Implemented (Assignment 2 Scope)
- **User Authentication:** Separate **Sign Up** and **Login** workflows backed by an **SQLite** database (`database/cardiocare.db`).
- **Password Security:** Passwords are hashed using **SHA-256** with salting before storage (no plain-text passwords).
- **Home Dashboard:** Project summary, key metrics, and workflow overview.
- **Patient Risk Prediction:** Interactive clinical form generating simulated risk scores, risk categories, and gauge visualizations.
- **Sample Visualizations:** Interactive Plotly charts analyzing age distribution, chest pain types, blood pressure, and cholesterol.
- **Dataset Overview & History:** Preview of UCI Heart Disease features, summary statistics, and SQLite-backed user assessment logs.

---

## 4. Folder Structure
```text
CardioCare_Navigator/
├── app.py                     # Main Streamlit application entry point
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .gitignore                 # Excludes venv, local SQLite DB, and .env files
├── .env.example               # Example environment configuration
├── database/
│   ├── __init__.py
│   └── db_manager.py          # SQLite connection, schema setup, hashing & queries
├── utils/
│   ├── __init__.py
│   └── risk_simulator.py      # Simulated risk scoring & sample UCI data generator
└── data/
    └── uci_heart_sample.csv   # Sample clinical dataset
```

---

## 5. Installation & Execution Steps

1. **Create and activate a Python virtual environment (`venv`):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit dashboard:**
   ```bash
   streamlit run app.py
   ```

---

## 6. Future Scope
In the final phase of the course project, the simulated prediction engine will be replaced with trained Machine Learning classification models (Data Preprocessing, EDA, Model Training, and Evaluation on the full UCI Heart Disease dataset).
