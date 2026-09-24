import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier


DATA_PATH = "analytics/titanic_clean.csv"
MODEL_PATH = "analytics/best_titanic_pipeline.joblib"

df = pd.read_csv(DATA_PATH)

feature_columns = [
    "pclass",
    "sex",
    "age",
    "sibsp",
    "parch",
    "fare",
    "embarked"
]

X = df[feature_columns]
y = df["survived"]

print("Dataset shape:", df.shape)
print("Features:", X.columns.tolist())
print("Target:", y.name)

# Numeric and categorical feature groups
numeric_features = [
    "pclass",
    "age",
    "sibsp",
    "parch",
    "fare"
]

categorical_features = [
    "sex",
    "embarked"
]

# Preprocessing for numeric features
numeric_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

# Preprocessing for categorical features
categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]
)

# Combine numeric and categorical preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ]
)

# Create the complete machine learning pipeline
model_pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=100,
                random_state=42
            )
        )
    ]
)

# Train the complete pipeline on all cleaned data
model_pipeline.fit(X, y)

print("Pipeline training completed.")

# Save the complete pipeline
joblib.dump(model_pipeline, MODEL_PATH)

print("Pipeline saved to:", MODEL_PATH)

# Reload the saved pipeline
loaded_pipeline = joblib.load(MODEL_PATH)

print("Pipeline reloaded successfully.")

# Create one raw passenger record
raw_passenger = pd.DataFrame([
    {
        "pclass": 1,
        "sex": "female",
        "age": 30,
        "sibsp": 0,
        "parch": 0,
        "fare": 80.0,
        "embarked": "C"
    }
])

# Make a prediction using the reloaded pipeline
prediction = loaded_pipeline.predict(raw_passenger)

print("Raw passenger input:")
print(raw_passenger)

print("Predicted survival:", prediction[0])

# Get survival probabilities
probabilities = loaded_pipeline.predict_proba(raw_passenger)

print("Probability of not surviving:", probabilities[0][0])
print("Probability of surviving:", probabilities[0][1])