import pandas as pd
from pathlib import Path


def main():
    input_file = Path("analytics/titanic_clean.csv")
    df = pd.read_csv(input_file)

    print("Cleaned dataset loaded.")
    print("Shape:", df.shape)

    # Overall survival rate
    overall_survival = df["survived"].mean() * 100

    print()
    print("OVERALL SURVIVAL RATE")
    print(f"{overall_survival:.2f}%")

    # Survival rate by sex
    print()
    print("SURVIVAL RATE BY SEX")

    female = df[df["sex"] == "female"]
    male = df[df["sex"] == "male"]

    female_survival = female["survived"].mean() * 100
    male_survival = male["survived"].mean() * 100

    print(f"Female: {female_survival:.2f}%")
    print(f"Male: {male_survival:.2f}%")

    # Survival rate by passenger class
    print()
    print("SURVIVAL RATE BY PCLASS")

    first_class = df[df["pclass"] == 1]
    second_class = df[df["pclass"] == 2]
    third_class = df[df["pclass"] == 3]

    print(f"1st Class: {first_class['survived'].mean() * 100:.2f}%")
    print(f"2nd Class: {second_class['survived'].mean() * 100:.2f}%")
    print(f"3rd Class: {third_class['survived'].mean() * 100:.2f}%")

    # Boolean masking using &
    print()
    print("SURVIVAL RATE BY SEX + PCLASS")

    female_first = df[
        (df["sex"] == "female") &
        (df["pclass"] == 1)
    ]

    female_second = df[
        (df["sex"] == "female") &
        (df["pclass"] == 2)
    ]

    female_third = df[
        (df["sex"] == "female") &
        (df["pclass"] == 3)
    ]

    male_first = df[
        (df["sex"] == "male") &
        (df["pclass"] == 1)
    ]

    male_second = df[
        (df["sex"] == "male") &
        (df["pclass"] == 2)
    ]

    male_third = df[
        (df["sex"] == "male") &
        (df["pclass"] == 3)
    ]

    print(
        f"Female + 1st Class: "
        f"{female_first['survived'].mean() * 100:.2f}%"
    )

    print(
        f"Female + 2nd Class: "
        f"{female_second['survived'].mean() * 100:.2f}%"
    )

    print(
        f"Female + 3rd Class: "
        f"{female_third['survived'].mean() * 100:.2f}%"
    )

    print(
        f"Male + 1st Class: "
        f"{male_first['survived'].mean() * 100:.2f}%"
    )

    print(
        f"Male + 2nd Class: "
        f"{male_second['survived'].mean() * 100:.2f}%"
    )

    print(
        f"Male + 3rd Class: "
        f"{male_third['survived'].mean() * 100:.2f}%"
    )

    # Boolean masking using |
    print()
    print("EXAMPLE OF OR MASKING")

    first_or_second = df[
        (df["pclass"] == 1) |
        (df["pclass"] == 2)
    ]

    print(
        "Passengers in 1st or 2nd class:",
        len(first_or_second)
    )

    print(
        "Survival rate for 1st or 2nd class:",
        f"{first_or_second['survived'].mean() * 100:.2f}%"
    )


if __name__ == "__main__":
    main()