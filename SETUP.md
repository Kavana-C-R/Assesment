# Quick Setup Guide

## Getting Started in 5 Minutes

### 1. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Download MovieLens Dataset

- Visit: https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
- Extract to project folder (should create `ml-latest-small/` directory)

### 3. Configure OMDb API (Optional)

```powershell
copy .env.example .env
```

Edit `.env` and add your API key from http://www.omdbapi.com/apikey.aspx

### 4. Run the Pipeline

```powershell
python etl.py
```

### 5. Query the Database

```powershell
# Install SQLite if not already installed
# Then run queries:
sqlite3 movies.db < queries.sql
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'pandas'"

```powershell
pip install -r requirements.txt
```

### "FileNotFoundError: CSV files not found"

Download and extract the MovieLens dataset to the project root.

### "OMDb API key not configured"

This is just a warning. The pipeline will work without API enrichment, but you'll miss director, plot, and other enriched data.

### Database locked error

Close any programs that might have the database open (DB Browser, other Python scripts, etc.)

## Testing the Setup

After running `etl.py`, verify your database:

```powershell
sqlite3 movies.db "SELECT COUNT(*) FROM movies;"
sqlite3 movies.db "SELECT COUNT(*) FROM ratings;"
sqlite3 movies.db "SELECT COUNT(*) FROM genres;"
```

Expected results:

- Movies: ~9,700
- Ratings: ~100,000
- Genres: ~20

## Next Steps

1. Open `movies.db` in DB Browser for SQLite (free GUI tool)
2. Run queries from `queries.sql`
3. Explore the data and create your own analyses
4. Modify `etl.py` to customize the pipeline

## Project Structure

```
Assessment/
├── ml-latest-small/         # MovieLens dataset (you download this)
│   ├── movies.csv
│   └── ratings.csv
├── etl.py                   # Main ETL pipeline script
├── schema.sql               # Database schema definition
├── queries.sql              # Analytical queries
├── requirements.txt         # Python dependencies
├── README.md               # Full documentation
├── SETUP.md                # This file
├── .env.example            # Environment template
├── .env                    # Your API key (create this)
├── .gitignore              # Git ignore rules
├── movies.db               # SQLite database (created by pipeline)
└── etl.log                 # Pipeline execution log
```
