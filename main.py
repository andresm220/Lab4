import pandas as pd
from pymongo import MongoClient, InsertOne
from datetime import datetime
from dotenv import load_dotenv
from tqdm import tqdm
import os

load_dotenv()
MONGODB_URI = "mongodb+srv://teto:" + os.getenv("ATLAS_PASSWORD") + "@bdos.fokjw1s.mongodb.net/?appName=BDOS"
client = MongoClient(MONGODB_URI)
db = client["ventasglp"]

datasets = {
    "ppp":"produccin-por-planta-productora.csv",
    "vcomercializadores":"ventas-de-comercializadores-de-glp.csv",
    "vdistribuidores":"ventas-de-distribuidor-envases-de-glp.csv",
    "vfraccionadores":"ventas-de-fraccionadores-de-glp.csv",
    "vpetroquimicas":"ventas-de-petroqumicas-de-glp.csv",
    "vproductores":"ventas-de-productores-de-glp.csv"
}

for collection_name, csv_path in datasets.items():
    col = db[collection_name]
    df = pd.read_csv("data/" + csv_path)
    df = df.where(pd.notnull(df), None)

    ops = []
    for row in df.to_dict(orient="records"):
        row["_ingested_at"] = datetime.utcnow()
        ops.append(InsertOne(row))

    CHUNK = 3000
    for i in tqdm(range(0, len(ops), CHUNK), desc=collection_name):
        res = col.bulk_write(ops[i:i+CHUNK], ordered=False)
        print(collection_name, "insertados:", res.inserted_count)

print("Bulkwrite completado")