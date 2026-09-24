import pandas as pd
from sklearn.model_selection import train_test_split


# Load cleaned Titanic data
df = pd.read_csv("analytics/titanic_clean.csv")

# Features selected for modeling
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

# Stratified 80/20 train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Original dataset shape:", df.shape)
print("X shape:", X.shape)
print("y shape:", y.shape)

print("\nTraining data shape:", X_train.shape)
print("Test data shape:", X_test.shape)

print("\nOverall target distribution:")
print(y.value_counts(normalize=True).sort_index())

print("\nTraining target distribution:")
print(y_train.value_counts(normalize=True).sort_index())

print("\nTest target distribution:")
print(y_test.value_counts(normalize=True).sort_index())

print("\nTraining target counts:")
print(y_train.value_counts().sort_index())

print("\nTest target counts:")
print(y_test.value_counts().sort_index())