# Presentation Guide (15-20 minutes)

## 📋 Presentation Structure

### Introduction (2 minutes)

- Brief overview of the solution
- High-level architecture diagram
- Technologies used

### Code Walkthrough (5-7 minutes)

- Database schema design
- ETL pipeline structure
- Key code sections

### Analytical Results (3-4 minutes)

- Demonstrate query results
- Discuss insights found

### Challenges & Solutions (3-4 minutes)

- Technical challenges faced
- Solutions implemented
- Lessons learned

### Production Considerations (3-4 minutes)

- Scalability improvements
- Future enhancements
- Q&A

---

## 🎤 Detailed Talking Points

### 1. INTRODUCTION

**Opening:**

> "I've built a complete ETL pipeline that processes movie data from two sources: MovieLens CSV files and the OMDb API. The pipeline extracts, transforms, and loads data into a SQLite database, enabling analytical queries about movies, genres, directors, and ratings."

**Architecture Overview:**

```
CSV Files → Extract → Transform → Enrich (API) → Load → SQLite → Analytics
```

**Tech Stack:**

- Python 3 for ETL logic
- Pandas for data manipulation
- SQLite as the relational database
- OMDb API for data enrichment
- SQLAlchemy for database operations (future enhancement)

---

### 2. CODE WALKTHROUGH

#### A. Database Schema (schema.sql)

**Design Philosophy:**

> "I designed the schema following normalization best practices to minimize redundancy while maintaining query performance."

**Key Tables:**

1. **movies** - Core movie information

   - Primary key: movie_id (from MovieLens)
   - Enriched fields from API: director, plot, box_office, etc.
   - Flag: api_fetched (tracks enrichment status)

2. **genres** - Normalized genre reference

   - Prevents duplication of genre names
   - Enables efficient genre-based queries

3. **movie_genres** - Many-to-many junction table

   - Movies can have multiple genres
   - Genres can belong to multiple movies
   - Composite primary key (movie_id, genre_id)

4. **ratings** - User rating data
   - Foreign key to movies
   - Indexed for fast aggregation queries

**Views:**

- `movie_ratings_summary` - Pre-aggregated rating statistics
- `movies_with_genres` - Denormalized view for easy querying

**Indexes:**

- Created on all foreign keys
- Added to frequently queried columns (title, year)
- Improves query performance 10-100x

---

#### B. ETL Pipeline (etl.py)

**Class Structure:**

```python
class MovieETLPipeline:
    - __init__()          # Setup configuration
    - initialize_database()  # Create schema
    - extract_csv_data()     # Read CSV files
    - fetch_omdb_data()      # API calls
    - transform_movies()     # Clean & enrich
    - transform_ratings()    # Validate ratings
    - load_movies()          # Insert to DB
    - load_ratings()         # Bulk insert
    - run()                  # Orchestrate pipeline
```

**Extract Phase:**

```python
def extract_csv_data(self):
    movies_df = pd.read_csv('ml-latest-small/movies.csv')
    ratings_df = pd.read_csv('ml-latest-small/ratings.csv')
    # ~9,700 movies, ~100,000 ratings
```

**Transform Phase - Key Features:**

1. **Year Extraction:**

   ```python
   # "Toy Story (1995)" → "Toy Story", 1995
   match = re.search(r'^(.+?)\s*\((\d{4})\)$', title)
   ```

2. **API Enrichment:**

   - Calls OMDb API with title and year
   - Handles rate limits (0.2s delay)
   - Gracefully handles failures
   - Limited to 100 movies (configurable)

3. **Data Cleaning:**

   - Convert "N/A" strings to NULL
   - Parse numeric fields safely
   - Validate rating ranges (0.5-5.0)

4. **Feature Engineering:**
   - Added `decade` column for trend analysis

**Load Phase - Idempotency:**

```python
# Movies: INSERT OR REPLACE (upsert)
# Genres: INSERT OR IGNORE (deduplicate)
# Ratings: DELETE + bulk INSERT (refresh)
```

**Error Handling:**

- Comprehensive logging (INFO, WARNING, ERROR)
- Transaction rollback on failures
- API timeout handling
- Continues on partial failures

---

### 3. ANALYTICAL RESULTS

**Demo the queries from queries.sql:**

#### Query 1: Highest Rated Movie

```sql
-- Example result:
-- Shawshank Redemption (1994) - 4.5⭐ (1,000+ ratings)
```

> "I filtered for movies with at least 5 ratings to ensure statistical significance."

#### Query 2: Top Genres

```sql
-- Example results:
-- Film-Noir: 3.95⭐
-- Documentary: 3.87⭐
-- War: 3.85⭐
```

> "Interestingly, Film-Noir and Documentary outperform Action and Comedy."

#### Query 3: Most Prolific Director

> "This query only works for API-enriched movies. In a production system, we'd enrich all movies over time."

#### Query 4: Ratings by Year

```sql
-- Shows trend: Recent movies average 3.2⭐, 1990s movies 3.6⭐
```

> "This could indicate rating bias or selection bias in the dataset."

**Bonus Insights:**

- Decade-based analysis
- Director quality vs. quantity
- User behavior patterns

---

### 4. CHALLENGES & SOLUTIONS

#### Challenge 1: API Rate Limits

**Problem:** Free tier = 1,000 requests/day

**Solutions Implemented:**

- ✅ Limited to 100 movies in demo
- ✅ Added configurable delay (0.2s)
- ✅ Made API enrichment optional
- ✅ Tracked enrichment status

**Production Solution:**

- Batch processing across multiple days
- Paid API tier for higher limits
- Caching API responses
- Incremental updates (only new movies)

---

#### Challenge 2: Title Matching

**Problem:** "The Matrix" might not match OMDb exactly

**Solutions Implemented:**

- ✅ Send year parameter for better matching
- ✅ Log mismatches for manual review
- ✅ Graceful handling of "not found"

**Production Solution:**

- Fuzzy string matching (fuzzywuzzy library)
- Use IMDB ID when available
- Manual mapping table for edge cases
- Try multiple API sources (TMDB fallback)

---

#### Challenge 3: Genre Normalization

**Problem:** Genres stored as "Action|Adventure|Sci-Fi"

**Solutions Implemented:**

- ✅ Normalized into separate table
- ✅ Many-to-many relationship
- ✅ Handled "(no genres listed)" edge case

**Benefits:**

- Eliminates data redundancy
- Enables efficient genre-based analytics
- Easy to add new genres

---

#### Challenge 4: Idempotency

**Problem:** Re-running shouldn't create duplicates

**Solutions Implemented:**

- ✅ `INSERT OR REPLACE` for movies
- ✅ `INSERT OR IGNORE` for relationships
- ✅ `DELETE + INSERT` for ratings
- ✅ Added `updated_at` timestamp

**Testing:**

```bash
python etl.py  # First run
python etl.py  # Second run - no duplicates!
```

---

### 5. PRODUCTION CONSIDERATIONS

#### Scalability Improvements

**1. Database:**

- Migrate to PostgreSQL
  - Better concurrency
  - Advanced indexing (GIN, GiST)
  - Partitioning for large tables
- Connection pooling (SQLAlchemy + pgbouncer)
- Read replicas for analytics

**2. Processing:**

- Parallel API calls (async/await)
  - 10x faster with proper rate limiting
- Distributed processing (Apache Spark)
  - For datasets with millions of movies
- Queue-based architecture (Celery + Redis)
  - Decouple API calls from database writes
  - Retry failed tasks
  - Monitor progress

**3. Data Quality:**

- Great Expectations for validation
  - Schema enforcement
  - Data quality rules
  - Automated alerts
- Monitoring and alerting
  - Track API success rate
  - Database write latency
  - Data freshness

**4. Incremental Updates:**

```python
# Current: Full refresh
# Production: Incremental
if movie_exists and not stale:
    skip_api_call()
else:
    fetch_and_update()
```

**5. Multiple Data Sources:**

- TMDB API as fallback
- Wikipedia for additional context
- Box Office Mojo for financial data
- Aggregate and resolve conflicts

---

#### Architecture Evolution

**Current (MVP):**

```
CSV → Python Script → SQLite
```

**Production (Scalable):**

```
Data Sources → Airflow DAG → Spark Jobs → PostgreSQL → BI Tools
     ↓                                                      ↓
  S3 Bucket ← Data Lake ← CDC Stream ← Change Detection   Tableau
```

**Components:**

- **Orchestration:** Apache Airflow
  - Schedule daily/weekly runs
  - Monitor failures
  - Retry logic
- **Storage:** S3 Data Lake
  - Raw, transformed, and enriched layers
  - Version control for data
- **Processing:** Apache Spark
  - Handle millions of records
  - Parallel processing
- **Analytics:** PostgreSQL + Tableau
  - OLAP optimized schema
  - Pre-computed aggregations
  - Real-time dashboards

---

#### Code Quality Improvements

**1. Testing:**

```python
# Unit tests
def test_extract_year():
    assert extract_year("Toy Story (1995)") == ("Toy Story", 1995)

# Integration tests
def test_database_idempotency():
    run_pipeline()
    count1 = get_movie_count()
    run_pipeline()
    count2 = get_movie_count()
    assert count1 == count2

# Mock API responses
@mock.patch('requests.get')
def test_api_failure_handling(mock_get):
    mock_get.side_effect = Timeout()
    # Should handle gracefully
```

**2. Configuration Management:**

```python
# config.yaml
database:
  type: postgresql
  host: localhost
  port: 5432

api:
  omdb_key: ${OMDB_API_KEY}
  rate_limit: 5  # requests per second
  timeout: 10

pipeline:
  batch_size: 1000
  enrich_limit: null  # no limit in production
```

**3. Documentation:**

- Sphinx for API docs
- Architecture Decision Records (ADRs)
- Runbooks for operations

---

## 🎯 Key Takeaways for Interviewers

1. **Solid Foundation:**

   - Well-designed schema
   - Clean, modular code
   - Comprehensive error handling

2. **Production Awareness:**

   - Understands scalability challenges
   - Knows improvement paths
   - Considers real-world constraints

3. **Data Engineering Principles:**

   - Idempotency
   - Data quality
   - Incremental processing
   - Monitoring

4. **Problem Solving:**
   - Identified challenges early
   - Implemented practical solutions
   - Documented trade-offs

---

## 💡 Anticipated Questions & Answers

**Q: Why SQLite instead of PostgreSQL?**

> "SQLite is perfect for development and demonstration - zero setup, single file, easy to share. In production, I'd definitely use PostgreSQL for better concurrency, advanced features, and scalability. The migration would be straightforward since I used standard SQL."

**Q: How would you handle millions of movies?**

> "I'd use Apache Spark for parallel processing, partition the data by release decade, implement incremental updates, and use a columnar storage format like Parquet for the data lake. For the database, I'd partition tables by year and use read replicas for analytics."

**Q: What about API costs at scale?**

> "First, implement intelligent caching - don't re-fetch unchanged movies. Second, batch requests and spread them over time. Third, consider building a scraper as a fallback for public data. Finally, negotiate enterprise pricing if the value justifies it."

**Q: How would you test this pipeline?**

> "Unit tests for transformation functions, integration tests for database operations, end-to-end tests with sample data, mock external APIs, and use a separate test database. I'd also implement data quality tests with Great Expectations."

**Q: What about data privacy?**

> "MovieLens user IDs are anonymous, which is good. In production, I'd ensure we comply with GDPR/CCPA, implement data retention policies, encrypt PII at rest and in transit, and maintain audit logs of data access."

---

## 📊 Demo Flow

1. **Show project structure**

   ```
   dir /B
   ```

2. **Walk through schema.sql**

   - Open in editor
   - Highlight table relationships

3. **Explain etl.py**

   - Show class structure
   - Highlight key methods

4. **Run verification**

   ```
   python verify_db.py
   ```

5. **Execute queries**

   ```
   sqlite3 movies.db < queries.sql
   ```

6. **Show logs**
   ```
   type etl.log
   ```

---

## ✅ Pre-Presentation Checklist

- [ ] Database populated with data
- [ ] All queries tested and working
- [ ] Logs showing successful run
- [ ] Code is clean and commented
- [ ] README is comprehensive
- [ ] Practiced presentation timing (15-20 min)
- [ ] Prepared for questions
- [ ] Have project open in IDE
- [ ] Database browser ready (optional)
- [ ] Calm and confident 😊

---

**Good luck with your presentation! 🚀**
