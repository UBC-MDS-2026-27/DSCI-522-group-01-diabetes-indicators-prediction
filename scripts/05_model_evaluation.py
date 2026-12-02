import pickle

#### TODO IMPORTANT: WE NEED PICKLE TO LOAD THE MODEL SAVED ON 04 SO WE CAN .PREDICT()

# predict diabetes using the test data
logistic_pred = logistic_search.predict(X_test) # PICKLE
dummy_pred = dummy_model.predict(X_test) # PICKLE

# calculate accuracy, precision, recall, F1 score and ROC AUC for both models
def get_scores(y_true, y_pred, y_prob):
    return {
        "Accuracy": accuracy_score(y_true, y_pred), # PICKLE
        "Precision": precision_score(y_true, y_pred, zero_division=0), # PICKLE
        "Recall": recall_score(y_true, y_pred, zero_division=0), # PICKLE
        "F1 score": f1_score(y_true, y_pred, zero_division=0), # PICKLE
        "ROC AUC": roc_auc_score(y_true, y_prob) # PICKLE
    }

# predicted probabilities for diabetes
logistic_prob = logistic_search.predict_proba(X_test)[:,1] # PICKLE
dummy_prob = dummy_model.predict_proba(X_test)[:,1] # PICKLE

# save results on the test set
score_results = pd.DataFrame( # PICKLE
    [get_scores(y_test, dummy_pred, dummy_prob), get_scores(y_test, logistic_pred, logistic_prob)], # PICKLE
    index=["Dummy classifier (baseline)", "Logistic regression"]
)

confusion_matrix = pd.crosstab( # PICKLE
    y_test, # PICKLE
    logistic_pred,
    rownames=["Actual diabetes status"],
    colnames=["Predicted diabetes status"]
)



###### THIS SECTION HAS TO OUTPUT FIGURES BECAUSE THEY RELY ON MODEL SCORES ETC

# accuracy, precision, recall, F1 score and ROC AUC in a df
score_results.round(3)

# confusion matrix with plain-language labels for display
# (the numeric version is kept for the calculations below)
status_labels = {0: "No diabetes", 1: "Diabetes or prediabetes"}
confusion_matrix.rename(index=status_labels, columns=status_labels)

