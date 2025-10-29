"""
Unit tests for tabular (SQL-based) ConceptNet interface.
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from conceptnet.core.tabular import ConceptNetDB, connect_conceptnet


class TestConceptNetDB:
    """Test ConceptNetDB class."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Check database exists."""
        cls.db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not cls.db_path.exists():
            pytest.skip(f"Database not found at {cls.db_path}")
    
    def test_connection(self):
        """Test database connection."""
        with connect_conceptnet(str(self.db_path)) as con:
            result = con.execute("SELECT COUNT(*) FROM cn.relation").fetchone()
            assert result[0] > 0
    
    def test_initialization(self):
        """Test ConceptNetDB initialization."""
        db = ConceptNetDB(db_path=str(self.db_path))
        assert db.db_path.exists()
    
    def test_get_all_relations(self):
        """Test getting all relations."""
        db = ConceptNetDB(db_path=str(self.db_path))
        relations = db.get_all_relations()
        
        assert isinstance(relations, list)
        assert len(relations) > 0
        assert 'synonym' in relations
        assert 'antonym' in relations
    
    def test_get_all_languages(self):
        """Test getting all languages."""
        db = ConceptNetDB(db_path=str(self.db_path))
        languages = db.get_all_languages()
        
        assert isinstance(languages, list)
        assert len(languages) > 0
        assert 'en' in languages
    
    def test_get_concepts_for_word(self):
        """Test concept retrieval."""
        db = ConceptNetDB(db_path=str(self.db_path))
        concepts = db.get_concepts_for_word("cat", language="en", limit=10)
        
        assert isinstance(concepts, list)
        assert len(concepts) > 0
        
        concept = concepts[0]
        assert 'id' in concept
        assert 'text' in concept
        assert 'language' in concept
        assert concept['text'] == 'cat'
        assert concept['language'] == 'en'
    
    def test_get_edges_for_word(self):
        """Test edge retrieval."""
        db = ConceptNetDB(db_path=str(self.db_path))
        edges = db.get_edges_for_word("happy", language="en", limit=20)
        
        assert isinstance(edges, list)
        assert len(edges) > 0
        
        edge = edges[0]
        assert 'relation' in edge
        assert 'start' in edge
        assert 'end' in edge
    
    def test_get_synonyms(self):
        """Test synonym retrieval."""
        db = ConceptNetDB(db_path=str(self.db_path))
        synonyms = db.get_synonyms("happy", language="en", limit=10)
        
        assert isinstance(synonyms, list)
        # Happy should have some synonyms
        assert len(synonyms) > 0
    
    def test_get_antonyms(self):
        """Test antonym retrieval."""
        db = ConceptNetDB(db_path=str(self.db_path))
        antonyms = db.get_antonyms("hot", language="en", limit=10)
        
        assert isinstance(antonyms, list)
        # Hot should have antonyms like cold
        if antonyms:
            assert any('cold' in ant.lower() for ant in antonyms)
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        db = ConceptNetDB(db_path=str(self.db_path))
        stats = db.get_statistics()
        
        assert isinstance(stats, dict)
        assert 'relation' in stats
        assert 'language' in stats
        assert 'edge' in stats
        assert stats['edge'] > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

