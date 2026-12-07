import pandas as pd

df = pd.read_csv("data_pipeline/output/books_clean.csv")

print(df.head())
print("Dataset shape:", df.shape)
df.info()


print("Missing values per column:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nData types:")
print(df.dtypes)
