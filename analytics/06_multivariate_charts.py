import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def main():
    input_file = Path("analytics/titanic_clean.csv")
    output_folder = Path("analytics/plots")
    output_folder.mkdir(exist_ok=True)

    df = pd.read_csv(input_file)

    print("Cleaned dataset loaded.")
    print("Shape:", df.shape)
    
    # CHART 1: Survival rate by sex and passenger class    

    survival_by_sex_class = (
        df.groupby(["sex", "pclass"], observed=True)["survived"]
        .mean()
        .reset_index()
    )

    survival_by_sex_class["survival_rate"] = (
        survival_by_sex_class["survived"] * 100
    )

    print()
    print("SURVIVAL RATE BY SEX AND PCLASS")
    print(
        survival_by_sex_class[
            ["sex", "pclass", "survival_rate"]
        ]
    )

    pivot_data = survival_by_sex_class.pivot(
        index="pclass",
        columns="sex",
        values="survival_rate"
    )

    ax = pivot_data.plot(
        kind="bar",
        figsize=(9, 6)
    )

    ax.set_title("Survival Rate by Sex and Passenger Class")
    ax.set_xlabel("Passenger Class")
    ax.set_ylabel("Survival Rate (%)")
    ax.legend(title="Sex")

    plt.xticks(rotation=0)
    plt.tight_layout()

    output_file = output_folder / "survival_by_sex_class.png"
    plt.savefig(output_file)
    plt.close()

    # CHART 2: Age distribution by survival status
    
    print()
    print("AGE STATISTICS BY SURVIVAL STATUS")

    age_by_survival = (
        df.groupby("survived", observed=True)["age"]
        .agg(["count", "mean", "median"])
    )

    print(age_by_survival)

    plt.figure(figsize=(8, 6))

    df.boxplot(
        column="age",
        by="survived"
    )

    plt.title("Age Distribution by Survival Status")
    plt.suptitle("")
    plt.xlabel("Survival Status (0 = Did Not Survive, 1 = Survived)")
    plt.ylabel("Age")

    plt.tight_layout()

    output_file = output_folder / "age_by_survival.png"
    plt.savefig(output_file)
    plt.close()

    print()
    print("Chart 2 saved to:")
    print(output_file)

    # CHART 3: Fare distribution by class and survival

    print()
    print("FARE STATISTICS BY PCLASS AND SURVIVAL")

    fare_summary = (
        df.groupby(["pclass", "survived"], observed=True)["fare"]
        .agg(["count", "mean", "median"])
    )

    print(fare_summary)

    # Create a combined category for the boxplot
    df["class_survival"] = (
        "Class " + df["pclass"].astype(str)
        + " - "
        + df["survived"].map({
            0: "Did not survive",
            1: "Survived"
        })
    )

    categories = [
        "Class 1 - Did not survive",
        "Class 1 - Survived",
        "Class 2 - Did not survive",
        "Class 2 - Survived",
        "Class 3 - Did not survive",
        "Class 3 - Survived"
    ]

    boxplot_data = [
        df.loc[df["class_survival"] == category, "fare"]
        for category in categories
    ]

    plt.figure(figsize=(11, 6))

    plt.boxplot(
        boxplot_data,
        tick_labels=categories
    )

    plt.title("Fare Distribution by Passenger Class and Survival")
    plt.xlabel("Passenger Class and Survival Status")
    plt.ylabel("Fare")

    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()

    output_file = output_folder / "fare_by_class_survival.png"
    plt.savefig(output_file)
    plt.close()

    print()
    print("Chart 3 saved to:")
    print(output_file)
   
    # CHART 4: Survival rate by embarkation port and sex    

    print()
    print("SURVIVAL RATE BY EMBARKATION PORT AND SEX")

    survival_by_port_sex = (
        df.groupby(["embark_town", "sex"], observed=True)["survived"]
        .mean()
        .reset_index()
    )

    survival_by_port_sex["survival_rate"] = (
        survival_by_port_sex["survived"] * 100
    )

    print(
        survival_by_port_sex[
            ["embark_town", "sex", "survival_rate"]
        ]
    )

    pivot_port_sex = survival_by_port_sex.pivot(
        index="embark_town",
        columns="sex",
        values="survival_rate"
    )

    ax = pivot_port_sex.plot(
        kind="bar",
        figsize=(9, 6)
    )

    ax.set_title("Survival Rate by Embarkation Port and Sex")
    ax.set_xlabel("Embarkation Port")
    ax.set_ylabel("Survival Rate (%)")
    ax.legend(title="Sex")

    plt.xticks(rotation=0)
    plt.tight_layout()

    output_file = output_folder / "survival_by_port_sex.png"
    plt.savefig(output_file)
    plt.close()

    print()
    print("Chart 4 saved to:")
    print(output_file)


if __name__ == "__main__":
    main()