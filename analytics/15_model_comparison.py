import pandas as pd


# Classification model results from the completed model runs
results = pd.DataFrame({
    "Model": [
        "Logistic Regression",
        "Decision Tree",
        "Random Forest"
    ],
    "Accuracy": [
        0.8089887640449438,
        0.7696629213483146,
        0.8202247191011236
    ],
    "Precision": [
        0.7833333333333333,
        0.6901408450704225,
        0.78125
    ],
    "Recall": [
        0.6911764705882353,
        0.7205882352941176,
        0.7352941176470589
    ],
    "F1 Score": [
        0.734375,
        0.7050359712230215,
        0.7575757575757576
    ],
    "ROC-AUC": [
        0.8609625668449199,
        0.754144385026738,
        0.8179144385026736
    ]
})


print("\nClassification Model Comparison")
print("=" * 80)

print(
    results.to_string(
        index=False,
        formatters={
            "Accuracy": "{:.4f}".format,
            "Precision": "{:.4f}".format,
            "Recall": "{:.4f}".format,
            "F1 Score": "{:.4f}".format,
            "ROC-AUC": "{:.4f}".format
        }
    )
)


# Save comparison table
results.to_csv(
    "analytics/model_comparison.csv",
    index=False
)

print("\nComparison table saved to:")
print("analytics/model_comparison.csv")