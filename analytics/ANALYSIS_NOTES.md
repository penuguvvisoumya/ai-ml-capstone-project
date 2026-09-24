 Titanic Analysis Notes

 Data loading and missing values

I loaded the Titanic dataset using `sns.load_dataset("titanic")` and saved the original data as `analytics/titanic.csv` before making any changes. The original dataset had 891 rows and 15 columns.

The columns with missing values were:

* `age`: 19.87%
* `embarked`: 0.22%
* `deck`: 77.22%
* `embark_town`: 0.22%

For `age`, the missing percentage was between 5% and 30%, so I filled the missing values using the median age, which was 28.0.

The missing values in `embarked` and `embark_town` were very small (0.22%). I removed the two rows where these values were missing. I did not want to introduce an artificial category for only two records.

The `deck` column had 77.22% missing values. Since most of the values were missing, I dropped this column instead of trying to impute such a large portion of it.

After cleaning, the dataset had 889 rows and 14 columns, with no missing values remaining.

For the later classification models, I used `pclass`, `sex`, `age`, `sibsp`, `parch`, `fare`, and `embarked` as input features and `survived` as the target. I left out columns such as `alive`, `class`, `who`, `adult_male`, `embark_town`, and `alone` because they were redundant or could duplicate information already represented by the selected features.

 Age and Fare distribution

After cleaning the dataset, I explored the distributions of age and fare using histograms and boxplots. I also calculated the IQR (Interquartile Range) to identify outliers instead of relying only on the visual plots.

 Age distribution

The age values were centered around adults in their late twenties.

* Mean: 29.32
* Median: 28.00
* Mode: 28.00

Using the IQR method:

* Q1: 22.0
* Q3: 35.0
* IQR: 13.0
* Lower bound: 2.5
* Upper bound: 54.5

There were 65 age outliers, which mainly represented very young children and older passengers. I kept these values because they are valid passenger ages and not data-entry errors.

 Fare distribution

The fare values were much more spread out than age.

* Mean: 32.10
* Median: 14.45
* Mode: 8.05

Using the IQR method:

* Q1: 7.90
* Q3: 31.00
* IQR: 23.10
* Lower bound: -26.76
* Upper bound: 65.66

There were 114 fare outliers. The fare distribution was right-skewed because a small number of passengers paid very high ticket prices, which pulled the mean well above the median.

 Survival analysis

I first looked at the overall survival rate and then compared survival using sex and passenger class. I used boolean masks with `&` and `|` in the analysis so that I could select passengers based on more than one condition.

The overall survival rate in the cleaned dataset was **38.25%**.

The survival rate by sex was:

* Female: **74.04%**
* Male: **18.89%**

There was also a clear difference across passenger classes:

* 1st class: **62.62%**
* 2nd class: **47.28%**
* 3rd class: **24.24%**

When sex and class were considered together, the differences were larger:

| Sex    | Class | Survival rate |
| ------ | ----: | ------------: |
| Female |   1st |        96.74% |
| Female |   2nd |        92.11% |
| Female |   3rd |        50.00% |
| Male   |   1st |        36.89% |
| Male   |   2nd |        15.74% |
| Male   |   3rd |        13.54% |

I also used an OR condition to select passengers from either 1st or 2nd class. There were 398 such passengers, and their survival rate was **55.53%**.

These are associations in this dataset. They do not by themselves establish that sex or passenger class caused a passenger to survive.

 Correlation analysis

For the correlation matrix, I used the six columns required for the analysis:

`survived`, `pclass`, `age`, `sibsp`, `parch`, and `fare`.

The two strongest relationships based on the absolute value of the off-diagonal correlation coefficients were:

1. `pclass` and `fare`: **-0.5482**
2. `sibsp` and `parch`: **0.4145**

The negative correlation between `pclass` and `fare` makes sense because passenger class and ticket price are related in this dataset. The positive correlation between `sibsp` and `parch` indicates that passengers travelling with more siblings or spouses also tended to have more parents or children recorded.

The correlation between `survived` and `pclass` was **-0.3355**, while the correlation between `survived` and `fare` was **0.2553**. These values show associations with survival, but correlation alone should not be interpreted as causation.

The complete correlation matrix was also visualized as a heatmap and saved as `analytics/plots/correlation_heatmap.png`.

Multivariate charts

 1. Survival rate by sex and passenger class

The survival rate was higher for female passengers than male passengers in all three passenger classes. Female survival was 96.74% in 1st class, 92.11% in 2nd class, and 50.00% in 3rd class, while the corresponding male rates were 36.89%, 15.74%, and 13.54%. The difference between the groups was especially large in 1st and 2nd class.

 2. Age distribution by survival status

The median age was 28 for both passengers who survived and those who did not. The mean age was 30.03 for passengers who did not survive and 28.16 for passengers who survived, so the means differed by about 1.86 years. The boxplot also showed substantial overlap between the two groups, so age alone does not clearly separate the survival groups.

 3. Fare distribution by passenger class and survival

The largest difference in fare between survivors and non-survivors was seen in 1st class. The mean fare for 1st-class survivors was 95.84 compared with 64.68 for non-survivors, while the difference was much smaller in 2nd class and almost the same in 3rd class. The distributions were also strongly affected by high fare values, particularly in 1st class.

 4. Survival rate by embarkation port and sex

Female passengers had a higher survival rate than male passengers at all three embarkation ports. Female survival was 87.67% from Cherbourg, 75.00% from Queenstown, and 68.97% from Southampton, while male survival was 30.53%, 7.32%, and 17.46% respectively. These differences show an association between embarkation port, sex, and survival in this dataset, but the chart alone does not establish a causal relationship.

 Standardization and model preprocessing

 Exploratory standardization

I also explored standardization of `age` and `fare` using the z-score formula:

`z = (x - mean) / standard deviation`

Before standardization, the mean and standard deviation were:

| Feature |    Mean | Standard deviation |
| ------- | ------: | -----------------: |
| Age     | 29.3152 |            12.9849 |
| Fare    | 32.0967 |            49.6975 |

After applying the manual z-score calculation, both features had a mean very close to 0 and a standard deviation of 1. I also checked the result using `StandardScaler`.

This standardization was done as an exploratory exercise on the cleaned dataset. I did not use these already-standardized columns directly for model training.

 Train/test split

For classification, I separated the features from the `survived` target and used an 80/20 train/test split with `random_state=42`. I used stratification so that the proportion of survived and non-survived passengers stayed almost the same in both sets.

The resulting sizes were:

* Training set: 711 rows
* Test set: 178 rows

The overall target distribution was approximately 61.75% non-survivors and 38.25% survivors. The training and test distributions were almost the same after stratification.

 Model preprocessing

For model training, I used a `ColumnTransformer` so that numeric and categorical columns could be processed separately.

For numeric columns (`pclass`, `age`, `sibsp`, `parch`, and `fare`), I used median imputation followed by `StandardScaler`.

For categorical columns (`sex` and `embarked`), I used most-frequent imputation followed by one-hot encoding. I used `handle_unknown="ignore"` in the encoder so that an unseen category would not cause the prediction pipeline to fail.

The preprocessing was fitted as part of the training pipeline and then applied to the test data. This is important because statistics such as the mean, standard deviation, and imputation values should be learned from the training data rather than from the complete dataset. Using a Pipeline also helps prevent preprocessing information from leaking from the test set into the model.

 Classification models

I trained three classification models using the same training and test split: Logistic Regression, Decision Tree, and Random Forest. I evaluated each model using the confusion matrix, accuracy, precision, recall, F1 score, and ROC-AUC. These are standard classification metrics provided by scikit-learn.

The results on the test set were:

| Model               | Accuracy | Precision | Recall |     F1 | ROC-AUC |
| ------------------- | -------: | --------: | -----: | -----: | ------: |
| Logistic Regression |   80.90% |    78.33% | 69.12% | 73.44% |  86.10% |
| Decision Tree       |   76.97% |    69.01% | 72.06% | 70.50% |  75.41% |
| Random Forest       |   82.02% |    78.12% | 73.53% | 75.76% |  81.79% |

The Random Forest had the highest accuracy and F1 score among the three models on this test set. Logistic Regression had the highest ROC-AUC at 86.10%. The ROC curves for all three models were saved in the `analytics/plots` folder.

 Confusion matrices

The confusion matrices were:

**Logistic Regression**

```text
[[97, 13],
 [21, 47]]
```

This means 97 non-survivors were correctly predicted as non-survivors and 47 survivors were correctly predicted as survivors. There were 13 false positives and 21 false negatives.

**Decision Tree**

```text
[[88, 22],
 [19, 49]]
```

The Decision Tree correctly identified 88 non-survivors and 49 survivors. It had 22 false positives and 19 false negatives.

**Random Forest**

```text
[[96, 14],
 [18, 50]]
```

The Random Forest correctly identified 96 non-survivors and 50 survivors. It had 14 false positives and 18 false negatives.

 Class imbalance experiment

The target variable was somewhat imbalanced, with approximately 61.75% non-survivors and 38.25% survivors. I compared three Random Forest approaches using the same train/test split:

1. Baseline Random Forest
2. Random Forest with `class_weight="balanced"`
3. Random Forest trained on SMOTE-resampled training data

The results were:

| Approach                  | Precision | Recall |     F1 |
| ------------------------- | --------: | -----: | -----: |
| Baseline                  |    78.12% | 73.53% | 75.76% |
| `class_weight="balanced"` |    73.91% | 75.00% | 74.45% |
| SMOTE                     |    74.60% | 69.12% | 71.76% |

The balanced version increased recall slightly from 73.53% to 75.00%, but its precision and F1 score were lower than the baseline. The SMOTE version had lower recall and F1 than the baseline on this test split. Based on these results, I kept the baseline Random Forest for the final model rather than applying class balancing or SMOTE.

 Random Forest tuning

I used `GridSearchCV` to tune the Random Forest over three parameters: `n_estimators`, `max_depth`, and `max_features`. I tested 12 parameter combinations using 5-fold cross-validation and used F1 score as the scoring metric.

The best cross-validation configuration was:

* `n_estimators`: 200
* `max_depth`: 5
* `max_features`: `sqrt`
* Best cross-validation F1: **74.08%**

I also enabled `oob_score=True` for the Random Forest. The resulting OOB score was **82.14%**. In this experiment, the OOB score is an accuracy-based score because that is the default metric used by `RandomForestClassifier` when `oob_score=True`.

The tuned model's cross-validation F1 was slightly lower than the baseline Random Forest's F1 on our held-out test set (75.76%). Therefore, I did not automatically replace the baseline model just because GridSearchCV found a tuned configuration.

 Fare regression

I also built a multivariate linear regression model to predict `fare` using the other selected Titanic features.

The model was evaluated using MAE, RMSE, R², and Adjusted R².

| Metric      | Result |
| ----------- | -----: |
| MAE         |  21.10 |
| RMSE        |  41.70 |
| R²          |  0.348 |
| Adjusted R² |  0.309 |

The R² value of 0.348 means that the model explained about 34.8% of the variation in fare on the test data. The difference between R² and Adjusted R² is relatively small, but both indicate that the model does not explain all of the fare variation.

I also plotted the residuals against the predicted fare. The residual spread became wider at higher predicted fare values, and there were some large positive residuals. This suggests that the residual variance is not constant and gives visual evidence of heteroscedasticity. I did not perform a formal statistical test, so this conclusion is based on the residual plot.

The residual plot was saved as `analytics/plots/fare_regression_residuals.png`.

 Final model comparison

The final classification and regression results are summarized below.

 Classification

| Model               | Accuracy | Precision | Recall |     F1 | ROC-AUC |
| ------------------- | -------: | --------: | -----: | -----: | ------: |
| Logistic Regression |   80.90% |    78.33% | 69.12% | 73.44% |  86.10% |
| Decision Tree       |   76.97% |    69.01% | 72.06% | 70.50% |  75.41% |
| Random Forest       |   82.02% |    78.12% | 73.53% | 75.76% |  81.79% |

 Regression

| Model             |   MAE |  RMSE |    R² | Adjusted R² |
| ----------------- | ----: | ----: | ----: | ----------: |
| Linear Regression | 21.10 | 41.70 | 0.348 |       0.309 |

 Final classifier selection

For the three classification models, Random Forest had the highest test accuracy at 82.02% and the highest F1 score at 75.76%. Its precision was 78.12% and recall was 73.53%, giving a reasonable balance between the two on this test set. Logistic Regression had the highest ROC-AUC at 86.10%, so it performed better on that particular metric. Based on the overall test metrics used in this project, I selected the baseline Random Forest as the final classifier and saved the complete preprocessing and model pipeline using joblib.


