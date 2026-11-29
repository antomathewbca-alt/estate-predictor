import json
import joblib
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from modules.paths import HOUSE_DATA, MODEL_PATH, METRICS_PATH

NUM = ['total_sqft','bhk','bath','balcony']
CAT = ['state','location','area_type']

def main():
    df = pd.read_csv(HOUSE_DATA)
    df['bhk'] = pd.to_numeric(df['size'].str.extract(r'(\d+)')[0], errors='coerce')
    for c in NUM + ['price']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.replace([np.inf,-np.inf],np.nan).dropna(subset=NUM+CAT+['price'])
    df = df.query('total_sqft > 0 and bhk > 0 and bath > 0 and balcony >= 0 and price > 0').drop_duplicates(subset=NUM+CAT+['price'])
    X_train,X_test,y_train,y_test = train_test_split(df[NUM+CAT],df.price,test_size=.2,random_state=42)
    candidates = {'Baseline':DummyRegressor(strategy='median'), 'Linear Regression':LinearRegression(), 'Random Forest':RandomForestRegressor(n_estimators=100,random_state=42,n_jobs=2)}
    results, pipelines = {}, {}
    for name, estimator in candidates.items():
        prep = ColumnTransformer([('numeric','passthrough',NUM),('categorical',OneHotEncoder(handle_unknown='ignore'),CAT)])
        pipe = Pipeline([('preprocessor',prep),('model',estimator)])
        results[name] = {'validation_mae':float(-cross_val_score(pipe,X_train,y_train,cv=5,scoring='neg_mean_absolute_error').mean())}
        pipelines[name] = pipe
        print(name, results[name],flush=True)
    name = min(results,key=lambda n:results[n]['validation_mae'])
    model = pipelines[name].fit(X_train,y_train)
    pred = model.predict(X_test)
    metrics = dict(best_model=name,training_records=len(X_train),testing_records=len(X_test),mae=float(mean_absolute_error(y_test,pred)),rmse=float(np.sqrt(mean_squared_error(y_test,pred))),r2=float(r2_score(y_test,pred)),model_comparison=results)
    joblib.dump(model,MODEL_PATH,compress=3)
    METRICS_PATH.write_text(json.dumps(metrics,indent=2))
    print(metrics)

if __name__ == '__main__':
    main()
