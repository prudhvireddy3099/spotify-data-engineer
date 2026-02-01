"""
Simple local testing script using pandas (no Java/Spark required)
This script performs the same ETL operations as the AWS Glue script
"""

import pandas as pd
import os

print("🔄 Starting Spotify ETL Pipeline (Local Test)")
print("=" * 60)

# Configuration
INPUT_DIR = "./"
OUTPUT_DIR = "./output/parquet/"

# Read CSV files
print("\n📖 Reading CSV files...")

print("  → Reading albums.csv...")
albums_df = pd.read_csv(os.path.join(INPUT_DIR, "albums.csv"))
print(f"     ✓ Loaded {len(albums_df):,} rows")

print("  → Reading artist.csv...")
artist_df = pd.read_csv(os.path.join(INPUT_DIR, "artist.csv"))
print(f"     ✓ Loaded {len(artist_df):,} rows")

print("  → Reading tracks.csv...")
tracks_df = pd.read_csv(os.path.join(INPUT_DIR, "tracks.csv"))
print(f"     ✓ Loaded {len(tracks_df):,} rows")

# Show basic info
print("\n📊 Dataset Info:")
print(f"  Albums columns: {len(albums_df.columns)}")
print(f"  Artist columns: {len(artist_df.columns)}")
print(f"  Tracks columns: {len(tracks_df.columns)}")

# Perform inner joins
print("\n🔗 Performing inner joins...")

# Join albums with tracks on track_id
print("  → Joining albums with tracks...")
albums_tracks_joined = albums_df.merge(
    tracks_df,
    left_on="track_id",
    right_on="id",
    how="inner",
    suffixes=("", "_track")
)
print(f"     ✓ After albums-tracks join: {len(albums_tracks_joined):,} rows")

# Join the result with artist on artist_id
print("  → Joining with artist data...")
final_joined_df = albums_tracks_joined.merge(
    artist_df,
    left_on="artist_id",
    right_on="id",
    how="inner",
    suffixes=("", "_artist")
)
print(f"     ✓ Final joined dataset: {len(final_joined_df):,} rows")

# Show sample data
print("\n📋 Sample Data (first 3 rows):")
print(final_joined_df[['track_name', 'album_name', 'name', 'track_popularity', 'album_popularity', 'artist_popularity']].head(3))

# Show statistics
print("\n📈 Statistics:")
print(f"  Total rows: {len(final_joined_df):,}")
print(f"  Total columns: {len(final_joined_df.columns)}")
print(f"  Average track popularity: {final_joined_df['track_popularity'].mean():.2f}")
print(f"  Average album popularity: {final_joined_df['album_popularity'].mean():.2f}")
print(f"  Average artist popularity: {final_joined_df['artist_popularity'].mean():.2f}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Write to Parquet files
print(f"\n💾 Writing to Parquet files in {OUTPUT_DIR}...")
final_joined_df.to_parquet(
    os.path.join(OUTPUT_DIR, "spotify_joined.parquet"),
    engine='pyarrow',
    compression='snappy',
    index=False
)
print(f"     ✓ Successfully wrote Parquet file!")

# Verify output
print("\n✅ Verification:")
output_df = pd.read_parquet(os.path.join(OUTPUT_DIR, "spotify_joined.parquet"))
print(f"  ✓ Parquet file contains: {len(output_df):,} rows")
print(f"  ✓ Parquet file columns: {len(output_df.columns)}")

print("\n" + "=" * 60)
print("✅ Local ETL test completed successfully!")
print(f"📁 Output file: {OUTPUT_DIR}spotify_joined.parquet")
print("\n💡 Note: This is a local test. For production, use glue_etl_script.py on AWS Glue.")
