"""Rebuild analytics with Spark from a published Silver Delta snapshot."""

import argparse
import json
from pathlib import Path

from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

parser = argparse.ArgumentParser()
parser.add_argument("--lake", default="var/lake")
args = parser.parse_args()
root = Path(args.lake).resolve()
manifest = json.loads((root / "manifest.json").read_text())
builder = (
    SparkSession.builder.appName("enterprise-gold")
    .master("local[2]")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
)
spark = configure_spark_with_delta_pip(builder).getOrCreate()
try:
    silver = spark.read.format("delta").load(str(root / manifest["tables"]["silver"]))
    gold = silver.groupBy("country").agg(
        F.count("*").alias("orders"), F.sum("amount_cents").alias("revenue_cents")
    )
    gold.write.format("delta").mode("overwrite").save(str(root / "spark_gold"))
    gold.show()
finally:
    spark.stop()
