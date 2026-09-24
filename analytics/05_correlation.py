import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path


def main():
    input_file = Path("analytics/titanic_clean.csv")
    output_folder = Path("analytics/plots")
    output_folder.mkdir(exist_ok=True)

    df = pd.read_csv(input_file)

    # Exactly the six columns required by the assignment
    correlation_columns = [
        "survived",
        "pclass",
        "age",
        "sibsp",
        "parch",
        "fare"
    ]

    correlation_df = df[correlation_columns]

    correlation_matrix = correlation_df.corr()

    print("CORRELATION MATRIX")
    print()
    print(correlation_matrix)

    # Find the two strongest absolute correlations
    pairs = []

    for i in range(len(correlation_columns)):
        for j in range(i + 1, len(correlation_columns)):
            column_1 = correlation_columns[i]
            column_2 = correlation_columns[j]
            correlation_value = correlation_matrix.loc[column_1, column_2]

            pairs.append(
                (column_1, column_2, correlation_value)
            )

    pairs.sort(key=lambda x: abs(x[2]), reverse=True)

    print()
    print("TWO STRONGEST CORRELATIONS")
    print()

    for column_1, column_2, value in pairs[:2]:
        print(
            f"{column_1} and {column_2}: "
            f"{value:.4f} "
            f"(absolute value = {abs(value):.4f})"
        )

    # Heatmap
    plt.figure(figsize=(9, 7))

    sns.heatmap(
        correlation_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0
    )

    plt.title("Titanic Correlation Matrix")
    plt.tight_layout()

    output_file = output_folder / "correlation_heatmap.png"
    plt.savefig(output_file)
    plt.close()

    print()
    print("Correlation heatmap saved to:")
    print(output_file)


if __name__ == "__main__":
    main()