"""
Database Verification and Testing Script
Run this after the ETL pipeline to verify data integrity
"""

import sqlite3
import sys


def run_verification():
    """Run verification checks on the database"""
    
    print("=" * 70)
    print("DATABASE VERIFICATION REPORT")
    print("=" * 70)
    
    try:
        conn = sqlite3.connect('movies.db')
        cursor = conn.cursor()
        
        # Check 1: Table counts
        print("\n📊 TABLE RECORD COUNTS:")
        print("-" * 70)
        
        tables = ['movies', 'genres', 'movie_genres', 'ratings']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  {table:20} {count:>10,} records")
        
        # Check 2: Data quality
        print("\n🔍 DATA QUALITY CHECKS:")
        print("-" * 70)
        
        # Movies with missing years
        cursor.execute("SELECT COUNT(*) FROM movies WHERE release_year IS NULL")
        missing_years = cursor.fetchone()[0]
        print(f"  Movies missing release year: {missing_years}")
        
        # Movies enriched with API data
        cursor.execute("SELECT COUNT(*) FROM movies WHERE api_fetched = 1")
        enriched = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM movies")
        total = cursor.fetchone()[0]
        print(f"  Movies enriched with API:    {enriched} / {total} ({enriched/total*100:.1f}%)")
        
        # Ratings distribution
        cursor.execute("""
            SELECT rating, COUNT(*) as count 
            FROM ratings 
            GROUP BY rating 
            ORDER BY rating
        """)
        print(f"\n  Ratings distribution:")
        for rating, count in cursor.fetchall():
            bar = '█' * int(count / 1000)
            print(f"    {rating:3.1f} ⭐ {count:>8,} {bar}")
        
        # Check 3: Sample data
        print("\n📝 SAMPLE RECORDS:")
        print("-" * 70)
        
        cursor.execute("""
            SELECT m.title, m.release_year, m.director, COUNT(r.rating_id) as num_ratings
            FROM movies m
            LEFT JOIN ratings r ON m.movie_id = r.movie_id
            WHERE m.api_fetched = 1
            GROUP BY m.movie_id
            ORDER BY num_ratings DESC
            LIMIT 5
        """)
        
        print("  Top rated movies with API data:")
        for title, year, director, num_ratings in cursor.fetchall():
            print(f"    • {title} ({year}) - {director} - {num_ratings} ratings")
        
        # Check 4: Query test
        print("\n🎯 QUERY VALIDATION:")
        print("-" * 70)
        
        # Test Query 1: Highest rated movie
        cursor.execute("""
            SELECT m.title, m.release_year, ROUND(AVG(r.rating), 2) as avg_rating
            FROM movies m
            INNER JOIN ratings r ON m.movie_id = r.movie_id
            GROUP BY m.movie_id
            HAVING COUNT(r.rating_id) >= 5
            ORDER BY avg_rating DESC
            LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            title, year, rating = result
            print(f"  ✓ Highest rated movie: {title} ({year}) - {rating}⭐")
        
        # Test Query 2: Top genre
        cursor.execute("""
            SELECT g.genre_name, ROUND(AVG(r.rating), 2) as avg_rating
            FROM genres g
            INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
            INNER JOIN ratings r ON mg.movie_id = r.movie_id
            GROUP BY g.genre_id
            HAVING COUNT(r.rating_id) >= 100
            ORDER BY avg_rating DESC
            LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            genre, rating = result
            print(f"  ✓ Top rated genre: {genre} - {rating}⭐")
        
        # Test Query 3: Top director
        cursor.execute("""
            SELECT m.director, COUNT(DISTINCT m.movie_id) as num_movies
            FROM movies m
            WHERE m.director IS NOT NULL AND m.director != 'N/A'
            GROUP BY m.director
            ORDER BY num_movies DESC
            LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            director, count = result
            print(f"  ✓ Most prolific director: {director} - {count} movies")
        
        # Test Query 4: Recent year average
        cursor.execute("""
            SELECT m.release_year, ROUND(AVG(r.rating), 2) as avg_rating
            FROM movies m
            INNER JOIN ratings r ON m.movie_id = r.movie_id
            WHERE m.release_year IS NOT NULL
            GROUP BY m.release_year
            ORDER BY m.release_year DESC
            LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            year, rating = result
            print(f"  ✓ Most recent year avg rating: {year} - {rating}⭐")
        
        print("\n" + "=" * 70)
        print("✅ VERIFICATION COMPLETE - Database is ready for queries!")
        print("=" * 70)
        
        conn.close()
        return True
        
    except sqlite3.Error as e:
        print(f"\n❌ Database error: {e}")
        return False
    except FileNotFoundError:
        print("\n❌ Database file 'movies.db' not found!")
        print("   Please run 'python etl.py' first to create the database.")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
