# Architecture Diagrams

These diagrams illustrate the Movie Data Pipeline architecture.

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────┐              ┌──────────────────┐         │
│  │  MovieLens CSV   │              │    OMDb API      │         │
│  ├──────────────────┤              ├──────────────────┤         │
│  │ • movies.csv     │              │ • Director       │         │
│  │ • ratings.csv    │              │ • Plot           │         │
│  │ • ~9,700 movies  │              │ • Box Office     │         │
│  │ • ~100k ratings  │              │ • IMDb Rating    │         │
│  └────────┬─────────┘              └────────┬─────────┘         │
│           │                                  │                   │
└───────────┼──────────────────────────────────┼───────────────────┘
            │                                  │
            │         ┌────────────────────────┘
            │         │
            ▼         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       ETL PIPELINE (etl.py)                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  1. EXTRACT                                              │   │
│  │     • Read CSV files (pandas)                            │   │
│  │     • Fetch API data (requests)                          │   │
│  │     • Handle rate limits & errors                        │   │
│  └──────────────────┬───────────────────────────────────────┘   │
│                     │                                            │
│                     ▼                                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  2. TRANSFORM                                            │   │
│  │     • Extract year from title                            │   │
│  │     • Parse pipe-separated genres                        │   │
│  │     • Clean & validate data                              │   │
│  │     • Merge CSV + API data                               │   │
│  │     • Feature engineering (decade)                       │   │
│  └──────────────────┬───────────────────────────────────────┘   │
│                     │                                            │
│                     ▼                                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  3. LOAD                                                 │   │
│  │     • Initialize schema (schema.sql)                     │   │
│  │     • Insert movies (idempotent)                         │   │
│  │     • Normalize genres                                   │   │
│  │     • Load ratings (bulk insert)                         │   │
│  │     • Create indexes & views                             │   │
│  └──────────────────┬───────────────────────────────────────┘   │
│                     │                                            │
└─────────────────────┼────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DATABASE (movies.db)                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐            │
│  │   movies    │  │   genres    │  │   ratings    │            │
│  ├─────────────┤  ├─────────────┤  ├──────────────┤            │
│  │ movie_id PK │  │ genre_id PK │  │ rating_id PK │            │
│  │ title       │  │ genre_name  │  │ user_id      │            │
│  │ year        │  └─────────────┘  │ movie_id FK  │            │
│  │ director    │                    │ rating       │            │
│  │ plot        │  ┌──────────────┐  │ timestamp    │            │
│  │ box_office  │  │movie_genres  │  └──────────────┘            │
│  │ ...         │  ├──────────────┤                              │
│  └─────────────┘  │ movie_id FK  │                              │
│                    │ genre_id FK  │                              │
│                    └──────────────┘                              │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                   ANALYTICS (queries.sql)                        │
├─────────────────────────────────────────────────────────────────┤
│  • Highest rated movies                                          │
│  • Top genres by rating                                          │
│  • Most prolific directors                                       │
│  • Rating trends over time                                       │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Database Schema (Entity Relationship Diagram)

```
┌─────────────────────────────────┐
│           movies                │
├─────────────────────────────────┤
│ PK │ movie_id      INTEGER      │
│    │ title         VARCHAR(500) │
│    │ release_year  INTEGER      │───────────┐
│    │ imdb_id       VARCHAR(20)  │           │
│    │ director      VARCHAR(500) │           │
│    │ plot          TEXT         │           │
│    │ box_office    VARCHAR(50)  │           │
│    │ runtime       VARCHAR(20)  │           │
│    │ imdb_rating   REAL         │           │
│    │ imdb_votes    VARCHAR(50)  │           │
│    │ metascore     VARCHAR(10)  │           │
│    │ awards        TEXT         │           │
│    │ poster_url    TEXT         │           │
│    │ api_fetched   BOOLEAN      │           │
│    │ created_at    TIMESTAMP    │           │
│    │ updated_at    TIMESTAMP    │           │
└─────────────────────────────────┘           │
                │                             │
                │ 1                           │ 1
                │                             │
                │ N                           │ N
                ▼                             ▼
┌─────────────────────────────────┐  ┌─────────────────────────────────┐
│        movie_genres             │  │           ratings               │
├─────────────────────────────────┤  ├─────────────────────────────────┤
│ PK │ movie_id      INTEGER   ───┼──│ PK │ rating_id    INTEGER      │
│ PK │ genre_id      INTEGER   ───┤  │    │ user_id      INTEGER      │
└─────────────────────────────────┘  │ FK │ movie_id     INTEGER   ───┘
                │                     │    │ rating       REAL         │
                │                     │    │ timestamp    INTEGER      │
                │ N                   │    │ created_at   TIMESTAMP    │
                │                     └─────────────────────────────────┘
                │ 1
                ▼
┌─────────────────────────────────┐
│           genres                │
├─────────────────────────────────┤
│ PK │ genre_id      INTEGER      │
│    │ genre_name    VARCHAR(100) │
└─────────────────────────────────┘

Relationships:
• movies ──< movie_genres >── genres  (Many-to-Many)
• movies ──< ratings                   (One-to-Many)
```

## 3. ETL Pipeline Flow

```
START
  │
  ▼
┌────────────────────────┐
│ Initialize Database    │
│ • Execute schema.sql   │
│ • Create tables        │
│ • Create indexes       │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ EXTRACT: CSV Files     │
│ • Read movies.csv      │
│ • Read ratings.csv     │
│ • Load into DataFrames │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ TRANSFORM: Movies      │
│ • Extract year         │
│ • Clean title          │
│ • Parse genres         │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐     ┌────────────────────┐
│ ENRICH: OMDb API       │────▶│ API Call           │
│ For each movie (100):  │     │ • GET request      │
│ • Build query          │     │ • With title+year  │
│ • Call API             │     │ • Parse response   │
│ • Parse response       │     │ • Handle errors    │
│ • Merge data           │     └────────────────────┘
│ • Sleep (rate limit)   │              │
└───────────┬────────────┘              │
            │◀──────────────────────────┘
            ▼
┌────────────────────────┐
│ TRANSFORM: Ratings     │
│ • Validate range       │
│ • Convert types        │
│ • Remove invalid       │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ LOAD: Movies           │
│ • INSERT OR REPLACE    │
│ • For each movie       │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ LOAD: Genres           │
│ • INSERT OR IGNORE     │
│ • Normalize genres     │
│ • Create mappings      │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ LOAD: Ratings          │
│ • DELETE existing      │
│ • Bulk INSERT          │
│ • 1000 rows/batch      │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Log Success            │
│ • Write to etl.log     │
│ • Display summary      │
└───────────┬────────────┘
            │
            ▼
          END
```

## 4. Production Architecture (Future State)

```
┌──────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                               │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐ │
│  │ MovieLens  │  │ OMDb API   │  │ TMDB API   │  │ Wikipedia  │ │
│  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘ │
└────────┼───────────────┼───────────────┼───────────────┼─────────┘
         │               │               │               │
         └───────────────┴───────────────┴───────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                            │
│                   ┌──────────────────┐                           │
│                   │  Apache Airflow  │                           │
│                   │  • DAG Scheduler │                           │
│                   │  • Retry Logic   │                           │
│                   │  • Monitoring    │                           │
│                   └────────┬─────────┘                           │
└────────────────────────────┼──────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER                               │
│         ┌──────────────────────────────────────┐                 │
│         │        Apache Spark Cluster          │                 │
│         │  ┌──────┐  ┌──────┐  ┌──────┐       │                 │
│         │  │Worker│  │Worker│  │Worker│       │                 │
│         │  └──────┘  └──────┘  └──────┘       │                 │
│         │  • Distributed Processing            │                 │
│         │  • Parallel API Calls                │                 │
│         │  • Data Validation                   │                 │
│         └──────────────┬───────────────────────┘                 │
└────────────────────────┼──────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│                    STORAGE LAYER                                  │
│  ┌──────────────────┐          ┌──────────────────┐             │
│  │   S3 Data Lake   │          │   PostgreSQL     │             │
│  │  ┌────────────┐  │          │  (OLTP)          │             │
│  │  │   Raw      │  │          │  • Normalized    │             │
│  │  │Transformed │  │          │  • Indexed       │             │
│  │  │ Enriched   │  │          │  • Partitioned   │             │
│  │  └────────────┘  │          └──────────────────┘             │
│  │  (Parquet)       │                                            │
│  └──────────────────┘          ┌──────────────────┐             │
│                                 │  Redshift/       │             │
│                                 │  Snowflake       │             │
│                                 │  (OLAP)          │             │
│                                 │  • Analytics     │             │
│                                 └──────────────────┘             │
└──────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│                   ANALYTICS LAYER                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │   Tableau    │  │   Metabase   │  │    APIs      │           │
│  │  Dashboards  │  │  Reports     │  │  Services    │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└──────────────────────────────────────────────────────────────────┘
```

## 5. Error Handling Flow

```
API Call
   │
   ▼
┌──────────────────┐
│ Try API Request  │
└────────┬─────────┘
         │
         ├─── Success ──────────────┐
         │                          │
         │                          ▼
         │                 ┌─────────────────┐
         │                 │ Parse Response  │
         │                 └────────┬────────┘
         │                          │
         │                          ▼
         │                 ┌─────────────────┐
         │                 │ Validate Data   │
         │                 └────────┬────────┘
         │                          │
         │                          ▼
         │                 ┌─────────────────┐
         │                 │ Merge with CSV  │
         │                 └────────┬────────┘
         │                          │
         │                          ▼
         │                    Continue
         │
         ├─── Timeout ─────────────┐
         │                          │
         │                          ▼
         │                 ┌─────────────────┐
         │                 │ Log Warning     │
         │                 │ Set NULL values │
         │                 └────────┬────────┘
         │                          │
         │                          ▼
         │                    Continue
         │
         ├─── Not Found ───────────┐
         │                          │
         │                          ▼
         │                 ┌─────────────────┐
         │                 │ Log Debug       │
         │                 │ Set NULL values │
         │                 └────────┬────────┘
         │                          │
         │                          ▼
         │                    Continue
         │
         └─── Other Error ─────────┐
                                   │
                                   ▼
                          ┌─────────────────┐
                          │ Log Error       │
                          │ Set NULL values │
                          └────────┬────────┘
                                   │
                                   ▼
                              Continue
```

---

**Note:** These diagrams can be created in professional tools like:

- draw.io (free, web-based)
- Lucidchart
- PlantUML (code-based)
- Mermaid (Markdown-based)

For the presentation, consider creating visual versions of these ASCII diagrams.
