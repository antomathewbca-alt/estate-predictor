import pytest
import pandas as pd
from modules.paths import LOCALITIES_DATA
from modules.nearby import haversine,get_nearby_places

def test_zero():
    assert haversine(10,76,10,76)==0

def test_distance():
    assert haversine(0,0,0,1)==pytest.approx(111.19,abs=.1)

def test_radius():
    r=pd.read_csv(LOCALITIES_DATA).iloc[0]
    p=get_nearby_places(r.state,r.location,radius=10)
    assert (p.distance_km<=10).all() and p.distance_km.is_monotonic_increasing
