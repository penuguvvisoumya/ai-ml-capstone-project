import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def calculate_iqr_outliers(df, column):
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outliers = df[
        (df[column] < lower_bound) |
        (df[column] > upper_bound)
    ]

    return q1, q3, iqr, lower_bound, upper_bound, len(outliers)


def main():
    input_file = Path("analytics/titanic_clean.csv")
    output_folder = Path("analytics/plots")
    output_folder.mkdir(exist_ok=True)

    df = pd.read_csv(input_file)

    print("Cleaned dataset loaded.")
    print("Shape:", df.shape)

    # AGE statistics
    age_mean = df["age"].mean()
    age_median = df["age"].median()
    age_mode = df["age"].mode()[0]

    print()
    print("AGE STATISTICS")
    print("Mean:", age_mean)
    print("Median:", age_median)
    print("Mode:", age_mode)

    age_q1, age_q3, age_iqr, age_lower, age_upper, age_outliers = calculate_iqr_outliers(
        df, "age"
    )

    print()
    print("AGE IQR ANALYSIS")
    print("Q1:", age_q1)
    print("Q3:", age_q3)
    print("IQR:", age_iqr)
    print("Lower bound:", age_lower)
    print("Upper bound:", age_upper)
    print("Number of outliers:", age_outliers)

    # FARE statistics
    fare_mean = df["fare"].mean()
    fare_median = df["fare"].median()
    fare_mode = df["fare"].mode()[0]

    print()
    print("FARE STATISTICS")
    print("Mean:", fare_mean)
    print("Median:", fare_median)
    print("Mode:", fare_mode)

    fare_q1, fare_q3, fare_iqr, fare_lower, fare_upper, fare_outliers = calculate_iqr_outliers(
        df, "fare"
    )

    print()
    print("FARE IQR ANALYSIS")
    print("Q1:", fare_q1)
    print("Q3:", fare_q3)
    print("IQR:", fare_iqr)
    print("Lower bound:", fare_lower)
    print("Upper bound:", fare_upper)
    print("Number of outliers:", fare_outliers)

    # Histograms
    plt.figure(figsize=(8, 5))
    plt.hist(df["age"], bins=20)
    plt.xlabel("Age")
    plt.ylabel("Number of passengers")
    plt.title("Distribution of Passenger Age")
    plt.tight_layout()
    plt.savefig(output_folder / "age_histogram.png")
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.hist(df["fare"], bins=20)
    plt.xlabel("Fare")
    plt.ylabel("Number of passengers")
    plt.title("Distribution of Passenger Fare")
    plt.tight_layout()
    plt.savefig(output_folder / "fare_histogram.png")
    plt.close()

    # Boxplots
    plt.figure(figsize=(8, 5))
    plt.boxplot(df["age"])
    plt.ylabel("Age")
    plt.title("Boxplot of Passenger Age")
    plt.tight_layout()
    plt.savefig(output_folder / "age_boxplot.png")
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.boxplot(df["fare"])
    plt.ylabel("Fare")
    plt.title("Boxplot of Passenger Fare")
    plt.tight_layout()
    plt.savefig(output_folder / "fare_boxplot.png")
    plt.close()

    print()
    print("Plots saved to:")
    print(output_folder)


if __name__ == "__main__":
    main()