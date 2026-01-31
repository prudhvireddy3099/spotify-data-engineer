-- Sample SQL queries for Amazon Athena
-- These queries can be run after the Glue Crawler creates the table

-- 1. Get top 10 most popular tracks
SELECT 
    track_name,
    album_name,
    name as artist_name,
    track_popularity,
    album_popularity,
    artist_popularity
FROM spotify_data
ORDER BY track_popularity DESC
LIMIT 10;

-- 2. Get artists with most tracks
SELECT 
    name as artist_name,
    COUNT(*) as track_count,
    AVG(track_popularity) as avg_track_popularity,
    artist_popularity,
    followers
FROM spotify_data
GROUP BY name, artist_popularity, followers
ORDER BY track_count DESC
LIMIT 20;

-- 3. Get albums by release date
SELECT 
    album_name,
    release_date,
    COUNT(*) as track_count,
    AVG(track_popularity) as avg_track_popularity,
    album_popularity
FROM spotify_data
WHERE release_date IS NOT NULL
GROUP BY album_name, release_date, album_popularity
ORDER BY release_date DESC
LIMIT 50;

-- 4. Get tracks by genre
SELECT 
    genre_0,
    COUNT(*) as track_count,
    AVG(track_popularity) as avg_track_popularity,
    AVG(artist_popularity) as avg_artist_popularity
FROM spotify_data
WHERE genre_0 IS NOT NULL
GROUP BY genre_0
ORDER BY track_count DESC
LIMIT 30;

-- 5. Get explicit vs non-explicit track statistics
SELECT 
    explicit,
    COUNT(*) as track_count,
    AVG(track_popularity) as avg_track_popularity,
    AVG(duration_sec) as avg_duration_seconds
FROM spotify_data
GROUP BY explicit;

-- 6. Get tracks by duration ranges
SELECT 
    CASE 
        WHEN duration_sec < 180 THEN 'Short (< 3 min)'
        WHEN duration_sec < 240 THEN 'Medium (3-4 min)'
        WHEN duration_sec < 300 THEN 'Long (4-5 min)'
        ELSE 'Very Long (> 5 min)'
    END as duration_range,
    COUNT(*) as track_count,
    AVG(track_popularity) as avg_track_popularity
FROM spotify_data
WHERE duration_sec IS NOT NULL
GROUP BY 
    CASE 
        WHEN duration_sec < 180 THEN 'Short (< 3 min)'
        WHEN duration_sec < 240 THEN 'Medium (3-4 min)'
        WHEN duration_sec < 300 THEN 'Long (4-5 min)'
        ELSE 'Very Long (> 5 min)'
    END
ORDER BY track_count DESC;
