from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_DIR = BASE_DIR / 'dataset'
MODELS_DIR = BASE_DIR / 'models'
STORAGE_DIR = BASE_DIR / 'storage'
for folder in (DATASET_DIR, MODELS_DIR, STORAGE_DIR):
    folder.mkdir(exist_ok=True)
HOUSE_DATA = DATASET_DIR / 'Real_Estate_House_Data.csv'
PLACES_DATA = DATASET_DIR / 'nearby_places.csv'
LOCALITIES_DATA = DATASET_DIR / 'localities.csv'
MODEL_PATH = MODELS_DIR / 'house_price_pipeline.joblib'
METRICS_PATH = MODELS_DIR / 'metrics.json'
DB_PATH = STORAGE_DIR / 'history.db'
