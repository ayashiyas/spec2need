import pandas as pd
from .config import DATA


class Catalogue:
    def __init__(self, data_dir=None):
        d = data_dir or DATA
        self.products = pd.read_csv(f"{d}/products.csv").fillna({"image_path": "", "url": "", "description": "", "features": "", "connector": ""})
        self.reviews = pd.read_csv(f"{d}/reviews.csv").dropna(subset=["product_id", "rating", "text"])
        self.data_dir = d
