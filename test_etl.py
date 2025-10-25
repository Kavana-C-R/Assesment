"""
Unit Tests for Movie ETL Pipeline
This is a template showing how to implement tests for the pipeline.

To run tests:
    pip install pytest pytest-cov
    pytest test_etl.py -v
    pytest test_etl.py --cov=etl --cov-report=html
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import sqlite3
import os
import sys

# Import the ETL pipeline class
from etl import MovieETLPipeline


class TestMovieETLPipeline:
    """Test suite for MovieETLPipeline class"""
    
    @pytest.fixture
    def pipeline(self, tmp_path):
        """Create a pipeline instance with temporary database"""
        db_path = tmp_path / "test_movies.db"
        return MovieETLPipeline(db_path=str(db_path), data_dir='test_data')
    
    def test_extract_year_from_title(self, pipeline):
        """Test year extraction from movie titles"""
        # Test normal case
        title, year = pipeline.extract_year_from_title("Toy Story (1995)")
        assert title == "Toy Story"
        assert year == 1995
        
        # Test title with extra spaces
        title, year = pipeline.extract_year_from_title("The Matrix  (1999)")
        assert title == "The Matrix"
        assert year == 1999
        
        # Test title without year
        title, year = pipeline.extract_year_from_title("Unknown Movie")
        assert title == "Unknown Movie"
        assert year is None
        
        # Test empty string
        title, year = pipeline.extract_year_from_title("")
        assert title == ""
        assert year is None
    
    @patch('requests.get')
    def test_fetch_omdb_data_success(self, mock_get, pipeline):
        """Test successful OMDb API call"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'Response': 'True',
            'Title': 'Toy Story',
            'Year': '1995',
            'Director': 'John Lasseter',
            'Plot': 'A cowboy doll is profoundly threatened...',
            'imdbRating': '8.3',
            'BoxOffice': '$191,796,233'
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Set API key
        pipeline.api_key = 'test_key'
        
        # Call the method
        result = pipeline.fetch_omdb_data('Toy Story', 1995)
        
        # Assertions
        assert result is not None
        assert result['Title'] == 'Toy Story'
        assert result['Director'] == 'John Lasseter'
        assert result['imdbRating'] == '8.3'
    
    @patch('requests.get')
    def test_fetch_omdb_data_not_found(self, mock_get, pipeline):
        """Test OMDb API call when movie is not found"""
        # Mock API response for movie not found
        mock_response = Mock()
        mock_response.json.return_value = {
            'Response': 'False',
            'Error': 'Movie not found!'
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        pipeline.api_key = 'test_key'
        result = pipeline.fetch_omdb_data('NonExistent Movie', 2025)
        
        assert result is None
    
    @patch('requests.get')
    def test_fetch_omdb_data_timeout(self, mock_get, pipeline):
        """Test OMDb API call with timeout"""
        # Mock timeout exception
        mock_get.side_effect = Exception("Timeout")
        
        pipeline.api_key = 'test_key'
        result = pipeline.fetch_omdb_data('Toy Story', 1995)
        
        assert result is None
    
    def test_fetch_omdb_data_no_api_key(self, pipeline):
        """Test API call when no API key is set"""
        pipeline.api_key = None
        result = pipeline.fetch_omdb_data('Toy Story', 1995)
        
        assert result is None
    
    def test_transform_movies_basic(self, pipeline):
        """Test basic movie transformation"""
        # Create sample DataFrame
        movies_df = pd.DataFrame({
            'movieId': [1, 2],
            'title': ['Toy Story (1995)', 'Jumanji (1995)'],
            'genres': ['Animation|Comedy|Family', 'Adventure|Fantasy']
        })
        
        # Transform without API enrichment
        result_df = pipeline.transform_movies(movies_df, enrich_with_api=False)
        
        # Assertions
        assert len(result_df) == 2
        assert 'clean_title' in result_df.columns
        assert 'release_year' in result_df.columns
        assert result_df.iloc[0]['clean_title'] == 'Toy Story'
        assert result_df.iloc[0]['release_year'] == 1995
        assert result_df.iloc[1]['clean_title'] == 'Jumanji'
        assert 'decade' in result_df.columns
        assert result_df.iloc[0]['decade'] == 1990
    
    def test_transform_ratings(self, pipeline):
        """Test ratings transformation"""
        # Create sample ratings DataFrame
        ratings_df = pd.DataFrame({
            'userId': [1, 2, 3, 4],
            'movieId': [1, 1, 2, 2],
            'rating': [4.0, 5.0, 3.5, 6.0],  # 6.0 is invalid
            'timestamp': [1234567890, 1234567891, 1234567892, 1234567893]
        })
        
        # Transform
        result_df = pipeline.transform_ratings(ratings_df)
        
        # Assertions - invalid rating (6.0) should be removed
        assert len(result_df) == 3
        assert result_df['rating'].max() <= 5.0
        assert result_df['rating'].min() >= 0.5
    
    def test_initialize_database(self, pipeline, tmp_path):
        """Test database initialization"""
        # Create a minimal schema file for testing
        schema_path = tmp_path / "schema.sql"
        schema_path.write_text("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY,
                title VARCHAR(500)
            );
            CREATE TABLE IF NOT EXISTS ratings (
                rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER,
                rating REAL
            );
        """)
        
        # Change working directory temporarily
        original_cwd = os.getcwd()
        os.chdir(tmp_path)
        
        try:
            pipeline.initialize_database()
            
            # Verify tables were created
            conn = sqlite3.connect(pipeline.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name IN ('movies', 'ratings')
            """)
            tables = cursor.fetchall()
            
            assert len(tables) == 2
            conn.close()
            
        finally:
            os.chdir(original_cwd)
    
    def test_load_movies_idempotency(self, pipeline, tmp_path):
        """Test that loading movies multiple times doesn't create duplicates"""
        # This is an integration test - would require full setup
        # Placeholder for now
        pass
    
    @pytest.mark.parametrize("title,expected_clean,expected_year", [
        ("Toy Story (1995)", "Toy Story", 1995),
        ("The Matrix (1999)", "The Matrix", 1999),
        ("Inception (2010)", "Inception", 2010),
        ("No Year", "No Year", None),
        ("", "", None),
    ])
    def test_extract_year_parametrized(self, pipeline, title, expected_clean, expected_year):
        """Parametrized test for year extraction"""
        clean, year = pipeline.extract_year_from_title(title)
        assert clean == expected_clean
        assert year == expected_year


class TestDataValidation:
    """Test suite for data validation"""
    
    def test_rating_range_validation(self):
        """Test that ratings are within valid range"""
        valid_ratings = [0.5, 1.0, 2.5, 3.0, 4.0, 5.0]
        invalid_ratings = [0.0, -1.0, 5.5, 10.0]
        
        for rating in valid_ratings:
            assert 0.5 <= rating <= 5.0
        
        for rating in invalid_ratings:
            assert not (0.5 <= rating <= 5.0)
    
    def test_movie_id_type(self):
        """Test that movie IDs are integers"""
        df = pd.DataFrame({
            'movieId': [1, 2, 3, 4, 5]
        })
        
        assert df['movieId'].dtype in ['int64', 'int32']


class TestEdgeCases:
    """Test edge cases and error scenarios"""
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrames"""
        empty_df = pd.DataFrame()
        assert len(empty_df) == 0
    
    def test_missing_values(self):
        """Test handling of missing values"""
        df = pd.DataFrame({
            'movieId': [1, 2, 3],
            'title': ['Movie 1 (2000)', None, 'Movie 3 (2002)'],
            'genres': ['Action', 'Drama', None]
        })
        
        # Count missing values
        assert df['title'].isna().sum() == 1
        assert df['genres'].isna().sum() == 1
    
    def test_special_characters_in_title(self):
        """Test handling of special characters"""
        pipeline = MovieETLPipeline()
        
        titles = [
            "Movie: The Sequel (2000)",
            "Movie's Title (2001)",
            "Movie & Another (2002)",
            "Movie - Part 1 (2003)"
        ]
        
        for title in titles:
            clean, year = pipeline.extract_year_from_title(title)
            assert year is not None  # All should extract year successfully


# Performance tests (optional)
class TestPerformance:
    """Performance tests for the pipeline"""
    
    @pytest.mark.slow
    def test_large_dataset_processing(self):
        """Test processing of large dataset"""
        # Create a large DataFrame
        large_df = pd.DataFrame({
            'movieId': range(10000),
            'title': [f'Movie {i} (2000)' for i in range(10000)],
            'genres': ['Action|Drama'] * 10000
        })
        
        pipeline = MovieETLPipeline()
        
        import time
        start = time.time()
        result = pipeline.transform_movies(large_df, enrich_with_api=False)
        elapsed = time.time() - start
        
        assert len(result) == 10000
        assert elapsed < 10  # Should complete in under 10 seconds


# Integration tests (would require test data)
class TestIntegration:
    """Integration tests for full pipeline"""
    
    @pytest.mark.integration
    def test_full_pipeline_run(self, tmp_path):
        """Test complete pipeline execution"""
        # This would require:
        # 1. Sample CSV files
        # 2. Mocked API responses
        # 3. Temporary database
        # 4. Verification of results
        pass


# Fixtures for test data
@pytest.fixture
def sample_movies_csv(tmp_path):
    """Create a sample movies.csv file"""
    csv_path = tmp_path / "movies.csv"
    csv_content = """movieId,title,genres
1,Toy Story (1995),Animation|Comedy|Family
2,Jumanji (1995),Adventure|Fantasy
3,GoldenEye (1995),Action|Adventure|Thriller
"""
    csv_path.write_text(csv_content)
    return csv_path


@pytest.fixture
def sample_ratings_csv(tmp_path):
    """Create a sample ratings.csv file"""
    csv_path = tmp_path / "ratings.csv"
    csv_content = """userId,movieId,rating,timestamp
1,1,4.0,964982703
1,2,4.0,964981247
2,1,5.0,964982224
2,3,3.5,964982931
"""
    csv_path.write_text(csv_content)
    return csv_path


# Run tests with coverage
if __name__ == "__main__":
    pytest.main([__file__, '-v', '--cov=etl', '--cov-report=term-missing'])
