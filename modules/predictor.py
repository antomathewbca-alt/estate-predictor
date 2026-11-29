import math
import joblib
import pandas as pd
from modules.paths import MODEL_PATH

def load_model():
    return joblib.load(MODEL_PATH)

def predict_price(model,state,location,area_type,total_sqft,bhk,bath,balcony):
    if not all(math.isfinite(x) for x in (total_sqft,bhk,bath,balcony)) or min(total_sqft,bhk,bath)<=0 or balcony<0:
        raise ValueError('Invalid property details')
    row = dict(state=state,location=location,area_type=area_type,total_sqft=total_sqft,bhk=bhk,bath=bath,balcony=balcony)
    price = float(model.predict(pd.DataFrame([row]))[0])
    if not math.isfinite(price) or price<=0:
        raise ValueError('Invalid predicted price')
    return round(price,2)
