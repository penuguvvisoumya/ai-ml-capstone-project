import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler


def main():
    input_file = Path("analytics/titanic_clean.csv")

    df = pd.read_csv(input_file)

    columns = ["age", "fare"]

    print("BEFORE STANDARDIZATION")
    print()

    for column in columns:
        print(column)
        print("Mean:", df[column].mean())
        print("Standard deviation:", df[column].std())
        print()

    # --------------------------------------------------
    # Manual standardization
    # --------------------------------------------------

    standardized_manual = df[columns].copy()

    for column in columns:
        mean_value = standardized_manual[column].mean()
        std_value = standardized_manual[column].std()

        standardized_manual[column] = (
            standardized_manual[column] - mean_value
        ) / std_value

    print("AFTER MANUAL STANDARDIZATION")
    print()

    for column in columns:
        print(column)
        print("Mean:", standardized_manual[column].mean())
        print("Standard deviation:", standardized_manual[column].std())
        print()

    # --------------------------------------------------
    # Verify using StandardScaler
    # --------------------------------------------------

    scaler = StandardScaler()

    standardized_scaler = scaler.fit_transform(df[columns])

    standardized_scaler_df = pd.DataFrame(
        standardized_scaler,
        columns=columns
    )

    print("AFTER STANDARDIZATION USING STANDARDSCALER")
    print()

    for column in columns:
        print(column)
        print("Mean:", standardized_scaler_df[column].mean())
        print("Standard deviation:", standardized_scaler_df[column].std())
        print()

    # --------------------------------------------------
    # Show first five rows
    # --------------------------------------------------

    print("FIRST 5 ROWS AFTER MANUAL STANDARDIZATION")
    print()

    print(standardized_manual.head())


if __name__ == "__main__":
    main()