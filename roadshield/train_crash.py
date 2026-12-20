"""Indian crash severity experiment with corridor holdout and explicit leakage exclusions."""
import json
import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, brier_score_loss, f1_score, precision_score, recall_score, roc_auc_score, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import joblib

from .storage import location

SOURCE = "data/raw/indian_highway_crashes/Accdataset_hk_PS_BAEL_Combined.csv"
FEATURES = ["hour", "Day_of_Week", "Accident_Location_A", "Road_Feature_E",
            "Road_Condition_F", "Intersection_Type_G", "Weather_Conditions_H",
            "Vehicle_Type_Involved_J_V1", "Vehicle_Type_Involved_J_V2", "Number_of_Vehicles"]


def load():
    df = pd.read_csv(location(SOURCE), low_memory=False)
    if not {"Accident_Severity_C", "Accident_Index", "Sl No"}.issubset(df):
        raise ValueError("Unexpected Indian highway schema")
    reset = np.flatnonzero(df["Accident_Index"].diff().lt(0))
    if len(reset) != 1:
        raise ValueError("Cannot verify two highway sections from index reset")
    boundary = int(reset[0])
    if min(boundary, len(df)-boundary) < 200:
        raise ValueError("Highway sections too small for validation")
    df["hour"] = pd.to_numeric(df["Time_of_Accident"].astype(str).str.slice(0,2),errors="coerce")
    for feature in FEATURES:
        df[feature] = df[feature].astype(str).replace({"nan":np.nan,"<NA>":np.nan})
    label = df["Accident_Severity_C"].astype(int)
    if not set(label.unique()).issubset({1,2,3,4}):
        raise ValueError("Unknown severity code")
    # Fatal or grievous crash, not a future-crash probability.
    y = label.isin([1,2]).astype(int)
    return df, y, boundary


def evaluate(y, probability):
    prediction = probability >= 0.5
    return {"severe_recall":float(recall_score(y,prediction,zero_division=0)),
            "severe_precision":float(precision_score(y,prediction,zero_division=0)),
            "severe_f1":float(f1_score(y,prediction,zero_division=0)),
            "pr_auc":float(average_precision_score(y,probability)),
            "roc_auc":float(roc_auc_score(y,probability)),
            "confusion_matrix_0_1":confusion_matrix(y,prediction,labels=[0,1]).tolist(),
            "brier":float(brier_score_loss(y,probability)),
            "test_prevalence":float(np.mean(y))}


def run():
    os.environ.setdefault("OMP_NUM_THREADS","2")
    df,y,boundary=load()
    X=df[FEATURES]
    train=np.arange(boundary)
    test=np.arange(boundary,len(df))
    encoder=ColumnTransformer([("categorical",Pipeline([
       ("impute",SimpleImputer(strategy="most_frequent")),
       ("onehot",OneHotEncoder(handle_unknown="ignore"))]),FEATURES)])
    models={"logistic_regression":LogisticRegression(max_iter=500,class_weight="balanced"),
            "random_forest":RandomForestClassifier(n_estimators=150,min_samples_leaf=5,
                max_depth=12,class_weight="balanced_subsample",n_jobs=2,random_state=42)}
    try:
        from xgboost import XGBClassifier
        models["xgboost"]=XGBClassifier(n_estimators=150,max_depth=4,learning_rate=0.05,
            subsample=0.85,colsample_bytree=0.85,eval_metric="logloss",n_jobs=2,random_state=42)
    except ImportError:
        pass
    report={"dataset_rows":len(df),"published_rows":3257,"corridor_1_rows":boundary,
      "corridor_2_rows":len(df)-boundary,"target":"Accident_Severity_C in {1 fatal, 2 grievous}",
      "validation":"Train on first corridor; test on second corridor (order verified by Accident_Index reset)",
      "excluded_for_leakage":["all casualty counts", "Accident_Severity_C", "classification", "accident index", "serial number", "date", "remarks", "collision nature", "causes"],
      "features":FEATURES,"train_class_counts":{str(k):int(v) for k,v in y.iloc[train].value_counts().items()},
      "test_class_counts":{str(k):int(v) for k,v in y.iloc[test].value_counts().items()},"models":{}}
    for name,model in models.items():
        pipeline=Pipeline([("encode",encoder),("model",model)])
        pipeline.fit(X.iloc[train],y.iloc[train])
        prob=pipeline.predict_proba(X.iloc[test])[:,1]
        report["models"][name]=evaluate(y.iloc[test],prob)
        artifact=location("models/trained/indian_crash_"+name+".joblib",True)
        if not artifact.exists():
            joblib.dump(pipeline,artifact,compress=3)
    report["models"]["prevalence_baseline"]=evaluate(y.iloc[test],np.repeat(float(y.iloc[train].mean()),len(test)))
    report["limitations"]=["Only two highway corridors; transfer to other Indian roads is unvalidated.",
      "Crash records have no non-crash exposure denominator and cannot predict crash occurrence.",
      "Severity coding inferred from casualty counts; publisher data dictionary still needed.",
      "Weather and road fields may be recorded after a collision, limiting real-time use."]
    location("results/indian_crash_metrics.json").write_text(json.dumps(report,indent=2))
    card="""# Indian highway crash severity model card

Training data: Zenodo 10.5281/zenodo.7773156, individual crash rows from two corridors. Target is fatal or grievous recorded crash severity versus minor or no injury. Models: logistic regression, random forest, and XGBoost if installed. Train on the first corridor and evaluate on the second. Inputs exclude casualty counts, severity, identifiers, and other outcome fields.

This is conditional injury severity among recorded crashes. It cannot estimate crash occurrence or nationwide fatality risk. The two corridor holdout provides a domain-shift check, not broad external validation. See `results/indian_crash_metrics.json` for actual metrics. Do not use for operational safety decisions without further independent validation.
"""
    location("models/trained/indian_crash_model_card.md").write_text(card)
    return report


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
