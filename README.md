# Logistic-Regression
# Diabetes Risk Prediction with Logistic Regression

This project trains a logistic regression model to predict diagnosed diabetes from health measurements, and serves it through a Flask web app with an interactive React interface.

> This is a learning project. Its output is a model estimate, not a medical diagnosis.

## Features

- Live risk score that updates as you change the inputs
- 3D orb built with Three.js that changes color and speed with the predicted risk
- Layout that adapts to desktop and mobile screens
- JSON prediction endpoint for use from other programs

## Dataset

The data is the [Diabetes Health Indicators Dataset](https://www.kaggle.com/datasets/mohankrishnathalla/diabetes-health-indicators-dataset) from Kaggle, with 100,000 rows and 31 columns. The target is `diagnosed_diabetes` (1 = diabetes, 0 = no diabetes).

The model uses 15 inputs:

| Group | Inputs |
|---|---|
| Personal | `age`, `bmi`, `waist_to_hip_ratio`, `physical_activity_minutes_per_week`, `family_history_diabetes` |
| Heart and lipids | `systolic_bp`, `diastolic_bp`, `cholesterol_total`, `hdl_cholesterol`, `ldl_cholesterol`, `triglycerides` |
| Blood sugar | `glucose_fasting`, `glucose_postprandial`, `insulin_level`, `hba1c` |

`diabetes_stage` and `diabetes_risk_score` are excluded to prevent target leakage.

## Model performance

The data was split 70/30 for training and testing (`random_state=42`). On the 30,000 test rows, accuracy is **80%**.

| Class | Precision | Recall | F1-score |
|---|---|---|---|
| No diabetes | 0.78 | 0.71 | 0.74 |
| Diabetes | 0.82 | 0.87 | 0.84 |

## Project structure

| File | Purpose |
|---|---|
| `LogisticRegression.ipynb` | Data exploration, training and evaluation |
| `LogisticRegression.pkl` | Saved model |
| `app.py` | Flask server and React interface |
| `requirements.txt` | Python dependencies |

## Run locally

The saved model was created with scikit-learn 1.10.0, so install that version.

```bash
git clone https://github.com/ATHARVA9777/Logistic-Regression.git
cd Logistic-Regression
pip install -r requirements.txt scikit-learn==1.10.0
python app.py
```

Then open `http://127.0.0.1:5000`.

## Deploy on Render

Create a new Web Service from this repository with these settings:

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `gunicorn app:app`

## API

| Method | Route | Description |
|---|---|---|
| GET | `/` | Web interface |
| GET | `/health` | Service status |
| POST | `/predict` | Takes all 15 inputs as JSON and returns `probability` and `prediction` |

## Limitations and next steps

- Training reached the 100-iteration limit without converging. Scaling the inputs or raising `max_iter` should be the next step.
- Some coefficients are counterintuitive: higher BMI, blood pressure and waist-to-hip ratio lower the predicted risk.
- The inputs include blood sugar measures such as HbA1c that are themselves used to diagnose diabetes, so this is not an early screening tool based on lifestyle alone.

## Author

[ATHARVA9777](https://github.com/ATHARVA9777)
