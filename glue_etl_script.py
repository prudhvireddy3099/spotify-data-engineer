import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.dynamicframe import DynamicFrame

## @params: [JOB_NAME]
args = getResolvedOptions(sys.argv, ['JOB_NAME'])

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# Configuration - Update these paths with your S3 bucket paths
S3_INPUT_BUCKET = "s3://your-bucket-name/raw-data/"
S3_OUTPUT_BUCKET = "s3://your-bucket-name/processed-data/"

# Read CSV files from S3
print("Reading CSV files from S3...")

# Read albums CSV
albums_dyf = glueContext.create_dynamic_frame.from_options(
    connection_type="s3",
    connection_options={"paths": [S3_INPUT_BUCKET + "albums.csv"]},
    format="csv",
    format_options={
        "withHeader": True,
        "separator": ","
    }
)

# Read artist CSV
artist_dyf = glueContext.create_dynamic_frame.from_options(
    connection_type="s3",
    connection_options={"paths": [S3_INPUT_BUCKET + "artist.csv"]},
    format="csv",
    format_options={
        "withHeader": True,
        "separator": ","
    }
)

# Read tracks CSV
tracks_dyf = glueContext.create_dynamic_frame.from_options(
    connection_type="s3",
    connection_options={"paths": [S3_INPUT_BUCKET + "tracks.csv"]},
    format="csv",
    format_options={
        "withHeader": True,
        "separator": ","
    }
)

print("Converting DynamicFrames to DataFrames for joins...")
# Convert DynamicFrames to DataFrames for easier joins
albums_df = albums_dyf.toDF()
artist_df = artist_dyf.toDF()
tracks_df = tracks_dyf.toDF()

# Perform inner joins
print("Performing inner joins...")

# Join albums with tracks on track_id
albums_tracks_joined = albums_df.join(
    tracks_df,
    albums_df.track_id == tracks_df.id,
    "inner"
)

# Join the result with artist on artist_id
final_joined_df = albums_tracks_joined.join(
    artist_df,
    albums_tracks_joined.artist_id == artist_df.id,
    "inner"
)

print(f"Joined dataset has {final_joined_df.count()} rows")

# Convert back to DynamicFrame
final_dyf = DynamicFrame.fromDF(final_joined_df, glueContext, "final_joined")

# Write to S3 as Parquet files
print("Writing to S3 as Parquet files...")
glueContext.write_dynamic_frame.from_options(
    frame=final_dyf,
    connection_type="s3",
    connection_options={"path": S3_OUTPUT_BUCKET},
    format="parquet"
)

print("ETL job completed successfully!")
job.commit()
