import math
import pandas as pd
from modules.paths import PLACES_DATA, LOCALITIES_DATA

def haversine(lat1,lon1,lat2,lon2):
    a,b = map(math.radians,(lat1,lat2))
    h = math.sin((b-a)/2)**2 + math.cos(a)*math.cos(b)*math.sin(math.radians(lon2-lon1)/2)**2
    return 12742*math.asin(math.sqrt(max(0,min(1,h))))

def get_nearby_places(state,location,category='All',radius=10):
    if radius<=0:
        raise ValueError('Radius must be positive')
    loc = pd.read_csv(LOCALITIES_DATA)
    loc = loc[(loc.state==state)&(loc.location==location)]
    if loc.empty:
        raise ValueError('Coordinates unavailable')
    p = loc.iloc[0]
    places = pd.read_csv(PLACES_DATA)
    places = places[places.state==state].copy()
    if category!='All':
        places = places[places.category==category].copy()
    places['distance_km'] = [haversine(p.latitude,p.longitude,r.latitude,r.longitude) for r in places.itertuples()]
    places = places[places.distance_km<=radius].sort_values('distance_km').copy()
    places['distance_km'] = places.distance_km.round(2)
    return places.reset_index(drop=True)
