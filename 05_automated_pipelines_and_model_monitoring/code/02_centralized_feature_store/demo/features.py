"""
Feast feature definitions 
Entity: cardholder_id
Feature view: transaction_stats
  - transaction_amount
  - transaction_frequency
  - average_spend
"""

from datetime import timedelta
from pathlib import Path

from feast import Entity, FeatureView, Field, FileSource, ValueType
from feast.types import Float64, Int64

DATA_PATH = str(Path(__file__).parent / "data" / "transactions.parquet")

# An entity is the business object that features are associated with.
cardholder = Entity(
    name="cardholder_id",
    value_type=ValueType.INT64,
    description="Unique identifier for each cardholder",
)

# This tells Feast where to find the raw data. `timestamp` column required for creating point-in-time correct datasets for model training.
transaction_source = FileSource(
    path=DATA_PATH,
    timestamp_field="event_timestamp",
)

# Create a feature view to group a set of features.
transaction_stats = FeatureView(
    name="transaction_stats",
    entities=[cardholder],
    ttl=timedelta(days=30),
    schema=[
        Field(name="transaction_amount", dtype=Float64),
        Field(name="transaction_frequency", dtype=Int64),
        Field(name="average_spend", dtype=Float64),
    ],
    source=transaction_source,
    description="Transaction statistics per cardholder",
)

# Use `feast apply`. This command parses your Python definitions and updates the feature store's
# registry which is Feast's record of what entities, sources and feature views exist.
# Note that `feast apply` only registers the definitions. It does not load any data.
# Getting training data from the offline store is a separate step.