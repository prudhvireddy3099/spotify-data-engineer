"""
Local testing script for Spotify ETL pipeline
This script can be run locally to test the ETL logic without AWS
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col
import os

# Initialize Spark Session
print("Initializing Spark Session...")
spark = SparkSession.builder \
    .appName("SpotifyETLLocalTest") \
    .master("local[*]") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

# Set log level to reduce verbosity
spark.sparkContext.setLogLevel("WARN")

# Configuration
INPUT_DIR = "./"  # Current directory where CSV files are located
OUTPUT_DIR = "./output/parquet/"  # Local output directory

print("Reading CSV files...")

# Read albums CSV
print("Reading albums.csv...")
albums_df = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv(os.path.join(INPUT_DIR, "albums.csv"))

print(f"Albums DataFrame: {albums_df.count()} rows")

# Read artist CSV
print("Reading artist.csv...")
artist_df = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv(os.path.join(INPUT_DIR, "artist.csv"))

print(f"Artist DataFrame: {artist_df.count()} rows")

# Read tracks CSV
print("Reading tracks.csv...")
tracks_df = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv(os.path.join(INPUT_DIR, "tracks.csv"))

print(f"Tracks DataFrame: {tracks_df.count()} rows")

# Show schema
print("\n=== Albums Schema ===")
albums_df.printSchema()
print("\n=== Artist Schema ===")
artist_df.printSchema()
print("\n=== Tracks Schema ===")
tracks_df.printSchema()

# Perform inner joins
print("\nPerforming inner joins...")

# Join albums with tracks on track_id
print("Joining albums with tracks...")
albums_tracks_joined = albums_df.join(
    tracks_df,
    albums_df.track_id == tracks_df.id,
    "inner"
)

print(f"After albums-tracks join: {albums_tracks_joined.count()} rows")

# Join the result with artist on artist_id
print("Joining with artist data...")
final_joined_df = albums_tracks_joined.join(
    artist_df,
    albums_tracks_joined.artist_id == artist_df.id,
    "inner"
)

print(f"\n=== Final Joined Dataset ===")
print(f"Total rows: {final_joined_df.count()}")
print(f"Total columns: {len(final_joined_df.columns)}")

# Show sample data
print("\n=== Sample Data (first 5 rows) ===")
final_joined_df.show(5, truncate=False)

# Show some statistics
print("\n=== Dataset Statistics ===")
print(f"Columns: {final_joined_df.columns[:10]}...")  # Show first 10 columns

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Write to Parquet files
print(f"\nWriting to Parquet files in {OUTPUT_DIR}...")
final_joined_df.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet(OUTPUT_DIR)

print(f"✅ Successfully wrote Parquet files to {OUTPUT_DIR}")

# Verify output
print("\n=== Verifying Output ===")
output_df = spark.read.parquet(OUTPUT_DIR)
print(f"Parquet file contains: {output_df.count()} rows")
print(f"Parquet file schema:")
output_df.printSchema()

print("\n✅ Local ETL test completed successfully!")
print(f"📁 Output files saved to: {OUTPUT_DIR}")

# Stop Spark session
spark.stop()
