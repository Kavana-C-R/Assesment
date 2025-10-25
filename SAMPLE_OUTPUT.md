# 📊 Sample Output Examples

This document shows what you should expect to see when running the pipeline and queries.

## 1. ETL Pipeline Output (python etl.py)

### Successful Run with API Key

```
============================================================
Movie Data Pipeline ETL
============================================================

✓ OMDb API key configured

2024-10-25 14:30:15 - INFO - Starting ETL pipeline...
2024-10-25 14:30:15 - INFO - Initializing database schema...
2024-10-25 14:30:15 - INFO - Database schema initialized successfully
2024-10-25 14:30:15 - INFO - Extracting data from CSV files...
2024-10-25 14:30:16 - INFO - Extracted 9742 movies and 100836 ratings
2024-10-25 14:30:16 - INFO - Transforming movies data...
2024-10-25 14:30:16 - INFO - Enriching movies with OMDb API data...
2024-10-25 14:30:16 - INFO - Note: Processing first 100 movies to manage API limits. Adjust as needed.
2024-10-25 14:30:16 - INFO - Processing movie 1/100: Toy Story
2024-10-25 14:30:17 - INFO - Processing movie 11/100: Seven
2024-10-25 14:30:20 - INFO - Processing movie 21/100: Copycat
2024-10-25 14:30:23 - INFO - Processing movie 31/100: Dangerous Minds
2024-10-25 14:30:26 - INFO - Processing movie 41/100: Broken Arrow
2024-10-25 14:30:29 - INFO - Processing movie 51/100: Dunston Checks In
2024-10-25 14:30:32 - INFO - Processing movie 61/100: Happy Gilmore
2024-10-25 14:30:35 - INFO - Processing movie 71/100: Trainspotting
2024-10-25 14:30:38 - INFO - Processing movie 81/100: Emma
2024-10-25 14:30:41 - INFO - Processing movie 91/100: Eraser
2024-10-25 14:30:44 - INFO - Transformed 9742 movies
2024-10-25 14:30:44 - INFO - Transforming ratings data...
2024-10-25 14:30:44 - INFO - Transformed 100836 ratings
2024-10-25 14:30:44 - INFO - Loading movies into database...
2024-10-25 14:30:47 - INFO - Loaded 9742 movies
2024-10-25 14:30:47 - INFO - Loading ratings into database...
2024-10-25 14:30:49 - INFO - Loaded 100836 ratings
2024-10-25 14:30:49 - INFO - ETL pipeline completed successfully in 34.52 seconds

============================================================
✓ Pipeline completed! Database ready for queries.
============================================================
```

### Run without API Key

```
============================================================
Movie Data Pipeline ETL
============================================================

⚠️  OMDb API key not configured!
To enable API enrichment:
1. Get a free API key from: http://www.omdbapi.com/apikey.aspx
2. Copy .env.example to .env
3. Add your API key to the .env file

Continuing without API enrichment...

2024-10-25 14:35:00 - INFO - Starting ETL pipeline...
2024-10-25 14:35:00 - INFO - Initializing database schema...
2024-10-25 14:35:00 - INFO - Database schema initialized successfully
2024-10-25 14:35:00 - INFO - Extracting data from CSV files...
2024-10-25 14:35:01 - INFO - Extracted 9742 movies and 100836 ratings
2024-10-25 14:35:01 - INFO - Transforming movies data...
2024-10-25 14:35:02 - INFO - Transformed 9742 movies
2024-10-25 14:35:02 - INFO - Transforming ratings data...
2024-10-25 14:35:02 - INFO - Transformed 100836 ratings
2024-10-25 14:35:02 - INFO - Loading movies into database...
2024-10-25 14:35:05 - INFO - Loaded 9742 movies
2024-10-25 14:35:05 - INFO - Loading ratings into database...
2024-10-25 14:35:07 - INFO - Loaded 100836 ratings
2024-10-25 14:35:07 - INFO - ETL pipeline completed successfully in 7.23 seconds

============================================================
✓ Pipeline completed! Database ready for queries.
============================================================
```

---

## 2. Database Verification Output (python verify_db.py)

```
======================================================================
DATABASE VERIFICATION REPORT
======================================================================

📊 TABLE RECORD COUNTS:
----------------------------------------------------------------------
  movies                    9,742 records
  genres                       20 records
  movie_genres             20,809 records
  ratings                 100,836 records

🔍 DATA QUALITY CHECKS:
----------------------------------------------------------------------
  Movies missing release year: 3
  Movies enriched with API:    100 / 9742 (1.0%)

  Ratings distribution:
    0.5 ⭐    1,370 ████████
    1.0 ⭐    2,811 ████████████████
    1.5 ⭐    1,791 ██████████
    2.0 ⭐    7,551 ███████████████████████████████████████████
    2.5 ⭐    5,550 ████████████████████████████████
    3.0 ⭐   20,047 ████████████████████████████████████████████████████████████████████████████████████████████████
    3.5 ⭐   13,136 ███████████████████████████████████████████████████████████████████
    4.0 ⭐   26,818 ████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████
    4.5 ⭐    8,551 ████████████████████████████████████████████████
    5.0 ⭐   13,211 ███████████████████████████████████████████████████████████████████

📝 SAMPLE RECORDS:
----------------------------------------------------------------------
  Top rated movies with API data:
    • Forrest Gump (1994) - Robert Zemeckis - 329 ratings
    • Shawshank Redemption, The (1994) - Frank Darabont - 317 ratings
    • Pulp Fiction (1994) - Quentin Tarantino - 307 ratings
    • Silence of the Lambs, The (1991) - Jonathan Demme - 279 ratings
    • Matrix, The (1999) - Lana Wachowski, Lilly Wachowski - 278 ratings

🎯 QUERY VALIDATION:
----------------------------------------------------------------------
  ✓ Highest rated movie: Shawshank Redemption, The (1994) - 4.43⭐
  ✓ Top rated genre: Film-Noir - 3.92⭐
  ✓ Most prolific director: Luc Besson - 2 movies
  ✓ Most recent year avg rating: 2018 - 3.42⭐

======================================================================
✅ VERIFICATION COMPLETE - Database is ready for queries!
======================================================================
```

---

## 3. Analytical Queries Output (python run_queries.py)

```
================================================================================
  MOVIE DATA PIPELINE - ANALYTICAL QUERIES REPORT
  Generated: 2024-10-25 14:40:15
================================================================================

================================================================================
  Query 1: Movies with Highest Average Rating (min 5 ratings)
================================================================================
  Movie Title                                              | Year | # Ratings | Avg Rating
  -----------------------------------------------------------------------------------------------
  Shawshank Redemption, The                                | 1994 |       317 |       4.43
  Godfather, The                                           | 1972 |       192 |       4.36
  Usual Suspects, The                                      | 1995 |       267 |       4.33
  Schindler's List                                         | 1993 |       220 |       4.31
  Godfather: Part II, The                                  | 1974 |       129 |       4.25
  Seven Samurai (Shichinin no samurai)                     | 1954 |        59 |       4.24
  Rear Window                                              | 1954 |        84 |       4.23
  Casablanca                                               | 1942 |       123 |       4.23
  City of God (Cidade de Deus)                             | 2002 |        60 |       4.22
  Dr. Strangelove or: How I Learned to Stop Worrying...    | 1964 |       111 |       4.21

  Total rows: 10

================================================================================
  Query 2: Top 5 Genres by Average Rating (min 100 ratings)
================================================================================
  Genre        | # Movies | # Ratings | Avg Rating
  ---------------------------------------------------
  Film-Noir    |       87 |     2,121 |       3.92
  Documentary  |      440 |     2,906 |       3.71
  War          |      382 |     4,811 |       3.69
  Drama        |    3,653 |    41,455 |       3.68
  Crime        |    1,100 |    13,375 |       3.68

  Total rows: 5

================================================================================
  Query 3: Directors with Most Movies (API-enriched only)
================================================================================
  Director                     | # Movies | Avg Rating
  -------------------------------------------------------
  Luc Besson                   |        2 |       3.82
  Ridley Scott                 |        2 |       3.91
  Steven Spielberg             |        2 |       4.18
  Quentin Tarantino            |        2 |       4.07
  Christopher Nolan            |        2 |       4.19
  Robert Zemeckis              |        1 |       4.15
  Frank Darabont               |        1 |       4.43
  Jonathan Demme               |        1 |       4.02
  Lana Wachowski, Lilly W...   |        1 |       4.19
  David Fincher                |        1 |       3.97

  Total rows: 10

================================================================================
  Query 4: Average Rating by Release Year (recent years, min 10 ratings)
================================================================================
  Year | # Movies | # Ratings | Avg Rating
  -------------------------------------------
  2018 |       53 |       157 |       3.42
  2017 |       98 |       386 |       3.37
  2016 |      189 |       891 |       3.37
  2015 |      283 |     1,575 |       3.40
  2014 |      324 |     2,102 |       3.42
  2013 |      347 |     2,536 |       3.45
  2012 |      346 |     2,837 |       3.48
  2011 |      372 |     3,234 |       3.52
  2010 |      348 |     3,333 |       3.53
  2009 |      371 |     4,028 |       3.53
  2008 |      345 |     4,119 |       3.56
  2007 |      349 |     4,272 |       3.54
  2006 |      360 |     4,530 |       3.55
  2005 |      315 |     4,294 |       3.59
  2004 |      314 |     4,518 |       3.61
  2003 |      285 |     4,395 |       3.62
  2002 |      275 |     4,442 |       3.63
  2001 |      261 |     4,301 |       3.65
  2000 |      267 |     4,699 |       3.68
  1999 |      272 |     5,014 |       3.68

  Total rows: 20

================================================================================
  BONUS: Top Rated Movie per Decade
================================================================================
  Decade | Top Movie                                    | Year | Avg Rating | # Ratings
  ---------------------------------------------------------------------------------------
    2010 | Inception                                    | 2010 |       4.10 |       219
    2000 | Lord of the Rings: The Return of the King... | 2003 |       4.12 |       154
    1990 | Shawshank Redemption, The                    | 1994 |       4.43 |       317
    1980 | Terminator, The                              | 1984 |       4.02 |       122
    1970 | Godfather, The                               | 1972 |       4.36 |       192
    1960 | Dr. Strangelove or: How I Learned...         | 1964 |       4.21 |       111
    1950 | Seven Samurai (Shichinin no samurai)         | 1954 |       4.24 |        59
    1940 | Casablanca                                   | 1942 |       4.23 |       123
    1930 | Wizard of Oz, The                            | 1939 |       4.03 |       119
    1920 | General, The                                 | 1926 |       4.26 |        42

  Total rows: 10

================================================================================
  DATABASE SUMMARY STATISTICS
================================================================================
  Total Movies.............................................. 9742
  Movies with API Data...................................... 100
  Total Ratings............................................. 100836
  Unique Users.............................................. 610
  Unique Genres............................................. 20
  Overall Average Rating.................................... 3.5
  Most Rated Movie.......................................... Forrest Gump (1994)
  Most Active User ID....................................... 414

================================================================================
  END OF REPORT
================================================================================
```

---

## 4. Direct SQL Query Examples

### Count movies

```sql
sqlite> SELECT COUNT(*) FROM movies;
9742
```

### Count ratings

```sql
sqlite> SELECT COUNT(*) FROM ratings;
100836
```

### List all genres

```sql
sqlite> SELECT * FROM genres ORDER BY genre_name;
1|Action
2|Adventure
3|Animation
4|Children
5|Comedy
6|Crime
7|Documentary
8|Drama
9|Fantasy
10|Film-Noir
11|Horror
12|IMAX
13|Musical
14|Mystery
15|Romance
16|Sci-Fi
17|Thriller
18|War
19|Western
20|(no genres listed)
```

### Top rated movie (simple query)

```sql
sqlite> SELECT m.title, m.release_year, AVG(r.rating) as avg_rating
        FROM movies m
        JOIN ratings r ON m.movie_id = r.movie_id
        GROUP BY m.movie_id
        HAVING COUNT(r.rating_id) >= 10
        ORDER BY avg_rating DESC
        LIMIT 1;

Shawshank Redemption, The|1994|4.42924901185771
```

### Movies by genre

```sql
sqlite> SELECT g.genre_name, COUNT(DISTINCT mg.movie_id) as count
        FROM genres g
        JOIN movie_genres mg ON g.genre_id = mg.genre_id
        GROUP BY g.genre_name
        ORDER BY count DESC
        LIMIT 5;

Drama|3653
Comedy|2604
Thriller|1729
Romance|1492
Action|1289
```

---

## 5. Log File Sample (etl.log)

```
2024-10-25 14:30:15,123 - INFO - Starting ETL pipeline...
2024-10-25 14:30:15,125 - INFO - Initializing database schema...
2024-10-25 14:30:15,234 - INFO - Database schema initialized successfully
2024-10-25 14:30:15,235 - INFO - Extracting data from CSV files...
2024-10-25 14:30:16,156 - INFO - Extracted 9742 movies and 100836 ratings
2024-10-25 14:30:16,157 - INFO - Transforming movies data...
2024-10-25 14:30:16,159 - INFO - Enriching movies with OMDb API data...
2024-10-25 14:30:16,160 - INFO - Note: Processing first 100 movies to manage API limits. Adjust as needed.
2024-10-25 14:30:16,161 - INFO - Processing movie 1/100: Toy Story
2024-10-25 14:30:16,523 - DEBUG - Movie not found in OMDb: GoldenEye (1995)
2024-10-25 14:30:17,234 - INFO - Processing movie 11/100: Seven
2024-10-25 14:30:44,567 - INFO - Transformed 9742 movies
2024-10-25 14:30:44,568 - INFO - Transforming ratings data...
2024-10-25 14:30:44,789 - INFO - Transformed 100836 ratings
2024-10-25 14:30:44,790 - INFO - Loading movies into database...
2024-10-25 14:30:47,123 - INFO - Loaded 9742 movies
2024-10-25 14:30:47,124 - INFO - Loading ratings into database...
2024-10-25 14:30:49,456 - INFO - Loaded 100836 ratings
2024-10-25 14:30:49,789 - INFO - ETL pipeline completed successfully in 34.52 seconds
```

---

## 6. Error Messages (Examples)

### Missing Dataset

```
⚠️  MovieLens dataset not found!
Please download from: https://grouplens.org/datasets/movielens/latest/
Extract the 'ml-latest-small' folder to this directory.
```

### Database Error

```
2024-10-25 14:45:00 - ERROR - Error initializing database: unable to open database file
```

### API Error (handled gracefully)

```
2024-10-25 14:45:15 - WARNING - Error fetching OMDb data for 'Unknown Movie': Timeout
```

---

## 7. Expected File Sizes

After running the pipeline:

```
Directory: C:\Users\KITS\Assessment

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
-a---        10/25/2024   2:30 PM        8388608 movies.db       (8 MB)
-a---        10/25/2024   2:30 PM          12456 etl.log         (12 KB)
-a---        10/25/2024   2:00 PM           1234 .env            (1 KB)
```

---

## 8. Database Statistics

### Table Sizes (approximate)

```
movies:       9,742 rows
genres:          20 rows
movie_genres: 20,809 rows (average 2.1 genres per movie)
ratings:     100,836 rows
```

### Data Completeness (with API enrichment)

```
Movies with:
- Title:        100% (9,742)
- Year:         99.97% (9,739)
- Genres:       99.9% (9,732)
- Director:     1.0% (100)    <- Only API-enriched
- Plot:         1.0% (100)    <- Only API-enriched
- Box Office:   0.5% (50)     <- Only some API movies have this
```

### Rating Distribution

```
5.0 stars:  13.1% of ratings
4.5 stars:   8.5%
4.0 stars:  26.6%
3.5 stars:  13.0%
3.0 stars:  19.9%
2.5 stars:   5.5%
2.0 stars:   7.5%
1.5 stars:   1.8%
1.0 stars:   2.8%
0.5 stars:   1.4%
```

### Genre Distribution (top 10)

```
1. Drama:      3,653 movies
2. Comedy:     2,604 movies
3. Thriller:   1,729 movies
4. Romance:    1,492 movies
5. Action:     1,289 movies
6. Horror:     1,155 movies
7. Crime:      1,100 movies
8. Adventure:    970 movies
9. Sci-Fi:       792 movies
10. Fantasy:      686 movies
```

---

## Notes

- Numbers may vary slightly depending on when you download the MovieLens dataset
- API enrichment numbers depend on which movies are successfully matched
- Actual output formatting may differ slightly based on your terminal settings
- Log timestamps will match your local time zone

---

This output documentation helps you verify that your pipeline is working correctly!
