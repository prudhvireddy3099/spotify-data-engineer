# Setup and Run Guide

## Option 1: Run on AWS Glue (Production)

### Prerequisites
- AWS Account
- AWS CLI configured with appropriate credentials
- S3 bucket created

### Step-by-Step Instructions

#### 1. Upload Data to S3
```bash
# Create S3 bucket (replace with your bucket name)
aws s3 mb s3://spotify-data-pipeline-raw

# Upload CSV files
aws s3 cp albums.csv s3://spotify-data-pipeline-raw/raw-data/
aws s3 cp artist.csv s3://spotify-data-pipeline-raw/raw-data/
aws s3 cp tracks.csv s3://spotify-data-pipeline-raw/raw-data/
```

#### 2. Update the ETL Script
Edit `glue_etl_script.py` and update these lines:
```python
S3_INPUT_BUCKET = "s3://spotify-data-pipeline-raw/raw-data/"
S3_OUTPUT_BUCKET = "s3://spotify-data-pipeline-raw/processed-data/"
```

#### 3. Create IAM Role for Glue
1. Go to AWS IAM Console
2. Create a new role with:
   - Trusted entity: AWS Glue
   - Permissions: `AmazonS3FullAccess` (or create custom policy with read/write access to your buckets)
   - Name: `GlueSpotifyETLRole`

#### 4. Create AWS Glue ETL Job
1. Go to AWS Glue Console → ETL Jobs → Add job
2. Job properties:
   - **Name**: `spotify-etl-job`
   - **IAM Role**: Select the role created in step 3
   - **Type**: Spark
   - **Glue version**: 3.0 or 4.0
   - **Language**: Python 3
   - **Script path**: Upload `glue_etl_script.py` to S3 and provide the path
   - **Temporary directory**: `s3://your-bucket/temp/`
3. Click "Save job and edit script"
4. Paste the contents of `glue_etl_script.py` into the script editor
5. Save the job

#### 5. Run the ETL Job
1. In the Glue Console, select your job
2. Click "Run job"
3. Monitor the job in the "Runs" tab
4. Check CloudWatch logs if there are any errors

#### 6. Create Glue Crawler
1. Go to AWS Glue Console → Crawlers → Add crawler
2. Configure:
   - **Name**: `spotify-parquet-crawler`
   - **Data source**: S3 path where Parquet files are stored (`s3://your-bucket/processed-data/`)
   - **IAM Role**: Same role as ETL job
   - **Database**: Create new database `spotify_db`
   - **Table prefix**: `spotify_` (optional)
3. Run the crawler to create the table schema

#### 7. Query with Athena
1. Go to Amazon Athena Console
2. Select database: `spotify_db`
3. Run queries from `athena_queries.sql` or create your own

---

## Option 2: Run Locally (Testing/Development)

You can test the ETL logic locally using PySpark. See `local_test.py` for a local testing script.

### Prerequisites for Local Testing
```bash
pip install pyspark pandas
```

### Run Local Test
```bash
python local_test.py
```

This will:
- Read CSV files from local directory
- Perform the same joins
- Save output as Parquet files locally
- Print statistics

---

## Troubleshooting

### Common Issues

1. **Permission Denied Errors**
   - Ensure IAM role has S3 read/write permissions
   - Check bucket policies

2. **File Not Found**
   - Verify S3 bucket paths are correct
   - Ensure CSV files are uploaded to the correct location

3. **Join Failures**
   - Check that `track_id` in albums.csv matches `id` in tracks.csv
   - Check that `artist_id` in albums.csv matches `id` in artist.csv

4. **Memory Issues**
   - Increase Glue job worker type (G.1X, G.2X, etc.)
   - Consider partitioning large datasets

---

## Next Steps

After running the ETL job:
1. Verify Parquet files are created in S3 output bucket
2. Run Glue Crawler to create table schema
3. Query data in Athena
4. Connect Power BI to Athena for visualization
