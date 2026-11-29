import pytest
import pandas as pd
from modules.paths import HOUSE_DATA
from modules.predictor import load_model,predict_price

def test_prediction():
    r=pd.read_csv(HOUSE_DATA).iloc[0]
    assert predict_price(load_model(),r.state,r.location,r.area_type,r.total_sqft,int(r['size'].split()[0]),r.bath,r.balcony)>0

def test_invalid():
    with pytest.raises(ValueError):
        predict_price(None,'Kerala','Vagamon','Built-up Area',-1,2,2,1)
