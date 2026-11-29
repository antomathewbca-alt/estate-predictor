import pandas as pd
from modules.paths import HOUSE_DATA,PLACES_DATA,LOCALITIES_DATA

def test_housing():
    df=pd.read_csv(HOUSE_DATA)
    assert len(df)>0 and (df.price>0).all() and (df.total_sqft>0).all()

def test_coordinates():
    for path in (PLACES_DATA,LOCALITIES_DATA):
        df=pd.read_csv(path)
        assert df.latitude.between(-90,90).all() and df.longitude.between(-180,180).all()

def test_coverage():
    df=pd.read_csv(HOUSE_DATA).merge(pd.read_csv(LOCALITIES_DATA),on=['state','location'],how='left',validate='many_to_one')
    assert df.latitude.notna().all()
