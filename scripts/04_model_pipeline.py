import pickle
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV


# select BMI as the prediction feature and diabetes as the target
X_train = train_df[["BMI"]] # output from 02
y_train = train_df["Diabetes_binary"] # output from 02

X_test = test_df[["BMI"]] # output from 02
y_test = test_df["Diabetes_binary"] # output from 02

# create the logistic regression model
logistic_model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

# baseline model: always predicts the most common class (no diabetes)
# used to check that our model does better than simply guessing
dummy_model = DummyClassifier(strategy="most_frequent")
dummy_model.fit(X_train, y_train)


# compare regular and balanced logistic regression
param_grid_logistic = {
    "logisticregression__class_weight": [None, "balanced"]
}

# use F1 score to balance precision and recall
logistic_search = GridSearchCV(
    estimator=logistic_model,
    param_grid=param_grid_logistic,
    cv=3,
    scoring="f1",
    n_jobs=-1
)

# train the model (semicolon hides the model printout)
logistic_search.fit(X_train, y_train);

# report the selected class weighting and cross-validation F1 score in plain language
best_weight = logistic_search.best_params_["logisticregression__class_weight"]
print("Selected model:", "class-balanced" if best_weight == "balanced" else "standard (unweighted)")
print("Mean cross-validation F1 score:", round(logistic_search.best_score_, 4))


#### TODO IMPORTANT: WE NEED PICKLE TO SAVE THE MODEL SO 05 evaluation can .PREDICT()