"""
Run all analytical queries and display results
This script executes all queries from queries.sql and formats the output
"""

import sqlite3
from datetime import datetime


def print_header(title):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_table(cursor, headers=None):
    """Print query results in a formatted table"""
    results = cursor.fetchall()
    
    if not results:
        print("  No results found.")
        return
    
    # Use column names from cursor if headers not provided
    if headers is None:
        headers = [description[0] for description in cursor.description]
    
    # Calculate column widths
    col_widths = [len(str(h)) for h in headers]
    for row in results:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val)))
    
    # Print header
    header_row = "  " + " | ".join(str(h).ljust(w) for h, w in zip(headers, col_widths))
    print(header_row)
    print("  " + "-" * (len(header_row) - 2))
    
    # Print rows
    for row in results:
        print("  " + " | ".join(str(val).ljust(w) for val, w in zip(row, col_widths)))
    
    print(f"\n  Total rows: {len(results)}")


def main():
    """Execute and display all analytical queries"""
    
    print("\n" + "=" * 80)
    print("  MOVIE DATA PIPELINE - ANALYTICAL QUERIES REPORT")
    print("  Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 80)
    
    try:
        conn = sqlite3.connect('movies.db')
        cursor = conn.cursor()
        
        # Query 1: Highest rated movie
        print_header("Query 1: Movies with Highest Average Rating (min 5 ratings)")
        cursor.execute("""
            SELECT 
                m.title as "Movie Title",
                m.release_year as "Year",
                COUNT(r.rating_id) as "# Ratings",
                ROUND(AVG(r.rating), 2) as "Avg Rating"
            FROM movies m
            INNER JOIN ratings r ON m.movie_id = r.movie_id
            GROUP BY m.movie_id, m.title, m.release_year
            HAVING COUNT(r.rating_id) >= 5
            ORDER BY AVG(r.rating) DESC, COUNT(r.rating_id) DESC
            LIMIT 10
        """)
        print_table(cursor)
        
        # Query 2: Top genres by rating
        print_header("Query 2: Top 5 Genres by Average Rating (min 100 ratings)")
        cursor.execute("""
            SELECT 
                g.genre_name as "Genre",
                COUNT(DISTINCT mg.movie_id) as "# Movies",
                COUNT(r.rating_id) as "# Ratings",
                ROUND(AVG(r.rating), 2) as "Avg Rating"
            FROM genres g
            INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
            INNER JOIN ratings r ON mg.movie_id = r.movie_id
            GROUP BY g.genre_id, g.genre_name
            HAVING COUNT(r.rating_id) >= 100
            ORDER BY AVG(r.rating) DESC
            LIMIT 5
        """)
        print_table(cursor)
        
        # Query 3: Director with most movies
        print_header("Query 3: Directors with Most Movies (API-enriched only)")
        cursor.execute("""
            SELECT 
                m.director as "Director",
                COUNT(DISTINCT m.movie_id) as "# Movies",
                ROUND(AVG(movie_ratings.avg_rating), 2) as "Avg Rating"
            FROM movies m
            LEFT JOIN (
                SELECT 
                    movie_id,
                    AVG(rating) as avg_rating
                FROM ratings
                GROUP BY movie_id
            ) movie_ratings ON m.movie_id = movie_ratings.movie_id
            WHERE m.director IS NOT NULL 
              AND m.director != 'N/A'
              AND m.api_fetched = 1
            GROUP BY m.director
            ORDER BY COUNT(DISTINCT m.movie_id) DESC, AVG(movie_ratings.avg_rating) DESC
            LIMIT 10
        """)
        print_table(cursor)
        
        # Query 4: Average rating by year
        print_header("Query 4: Average Rating by Release Year (recent years, min 10 ratings)")
        cursor.execute("""
            SELECT 
                m.release_year as "Year",
                COUNT(DISTINCT m.movie_id) as "# Movies",
                COUNT(r.rating_id) as "# Ratings",
                ROUND(AVG(r.rating), 2) as "Avg Rating"
            FROM movies m
            INNER JOIN ratings r ON m.movie_id = r.movie_id
            WHERE m.release_year IS NOT NULL
            GROUP BY m.release_year
            HAVING COUNT(r.rating_id) >= 10
            ORDER BY m.release_year DESC
            LIMIT 20
        """)
        print_table(cursor)
        
        # Bonus: Top movies by decade
        print_header("BONUS: Top Rated Movie per Decade")
        cursor.execute("""
            WITH decade_movies AS (
                SELECT 
                    (m.release_year / 10 * 10) as decade,
                    m.title,
                    m.release_year,
                    AVG(r.rating) as avg_rating,
                    COUNT(r.rating_id) as num_ratings,
                    ROW_NUMBER() OVER (
                        PARTITION BY (m.release_year / 10 * 10) 
                        ORDER BY AVG(r.rating) DESC, COUNT(r.rating_id) DESC
                    ) as rn
                FROM movies m
                INNER JOIN ratings r ON m.movie_id = r.movie_id
                WHERE m.release_year IS NOT NULL
                GROUP BY m.movie_id, decade, m.title, m.release_year
                HAVING COUNT(r.rating_id) >= 5
            )
            SELECT 
                decade as "Decade",
                title as "Top Movie",
                release_year as "Year",
                ROUND(avg_rating, 2) as "Avg Rating",
                num_ratings as "# Ratings"
            FROM decade_movies
            WHERE rn = 1
            ORDER BY decade DESC
        """)
        print_table(cursor)
        
        # Summary statistics
        print_header("DATABASE SUMMARY STATISTICS")
        
        stats = []
        
        cursor.execute("SELECT COUNT(*) FROM movies")
        stats.append(("Total Movies", cursor.fetchone()[0]))
        
        cursor.execute("SELECT COUNT(*) FROM movies WHERE api_fetched = 1")
        stats.append(("Movies with API Data", cursor.fetchone()[0]))
        
        cursor.execute("SELECT COUNT(*) FROM ratings")
        stats.append(("Total Ratings", cursor.fetchone()[0]))
        
        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM ratings")
        stats.append(("Unique Users", cursor.fetchone()[0]))
        
        cursor.execute("SELECT COUNT(*) FROM genres")
        stats.append(("Unique Genres", cursor.fetchone()[0]))
        
        cursor.execute("SELECT ROUND(AVG(rating), 2) FROM ratings")
        stats.append(("Overall Average Rating", cursor.fetchone()[0]))
        
        cursor.execute("""
            SELECT m.title 
            FROM movies m 
            INNER JOIN ratings r ON m.movie_id = r.movie_id 
            GROUP BY m.movie_id 
            ORDER BY COUNT(*) DESC 
            LIMIT 1
        """)
        stats.append(("Most Rated Movie", cursor.fetchone()[0]))
        
        cursor.execute("""
            SELECT user_id 
            FROM ratings 
            GROUP BY user_id 
            ORDER BY COUNT(*) DESC 
            LIMIT 1
        """)
        stats.append(("Most Active User ID", cursor.fetchone()[0]))
        
        for stat_name, stat_value in stats:
            print(f"  {stat_name:.<50} {stat_value}")
        
        print("\n" + "=" * 80)
        print("  END OF REPORT")
        print("=" * 80 + "\n")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"\n❌ Database error: {e}")
        print("   Make sure you've run 'python etl.py' first to create the database.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
