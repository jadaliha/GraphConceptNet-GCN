"""
Unit tests for graph-based ConceptNet interface.
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from conceptnet.core.graph import ConceptNetGraph


class TestConceptNetGraph:
    """Test ConceptNetGraph class."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Check database exists and initialize graph."""
        cls.db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not cls.db_path.exists():
            pytest.skip(f"Database not found at {cls.db_path}")
        
        print("\nInitializing ConceptNet Graph for testing...")
        cls.graph = ConceptNetGraph(db_path=str(cls.db_path), use_memory=True, verbose=True)
        cls.graph.connect()
        cls.graph.load_data()
        cls.graph.create_property_graph(language_filter='en')
    
    def test_initialization(self):
        """Test graph initialization."""
        assert self.graph.con is not None
        assert self.graph.graph_created is True
        assert self.graph.language_filter == 'en'
    
    def test_execute_sql(self):
        """Test raw SQL execution."""
        result = self.graph.execute("SELECT COUNT(*) FROM concept_vertices")
        assert len(result) > 0
        assert result[0][0] > 0
    
    def test_find_shortest_path(self):
        """Test shortest path finding."""
        # Try a simple path
        paths = self.graph.find_shortest_path('cat', 'pet', max_depth=4)
        
        assert isinstance(paths, list)
        
        # If found, validate structure
        if paths:
            path = paths[0]
            assert 'path' in path
            assert 'relations' in path
            assert 'length' in path
            assert path['path'][0] == 'cat'
            assert path['path'][-1] == 'pet'
            assert len(path['path']) == path['length'] + 1
            assert len(path['relations']) == path['length']
    
    def test_find_related_concepts(self):
        """Test finding related concepts."""
        related = self.graph.find_related_concepts('happy', limit=10)
        
        assert isinstance(related, list)
        
        if related:
            rel = related[0]
            assert 'from_concept' in rel
            assert 'relation' in rel
            assert 'to_concept' in rel
            assert 'weight' in rel
            assert rel['from_concept'] == 'happy'
    
    def test_find_related_concepts_filtered(self):
        """Test finding related concepts with relation filter."""
        synonyms = self.graph.find_related_concepts('happy', relation_type='synonym', limit=10)
        
        assert isinstance(synonyms, list)
        
        if synonyms:
            for syn in synonyms:
                assert syn['relation'] == 'synonym'
                assert syn['from_concept'] == 'happy'
    
    def test_find_common_connections(self):
        """Test finding common connections."""
        connections = self.graph.find_common_connections('cat', 'dog', limit=5)
        
        assert isinstance(connections, list)
        
        if connections:
            conn = connections[0]
            assert 'word1' in conn
            assert 'word2' in conn
            assert 'connecting_word' in conn
            assert conn['word1'] == 'cat'
            assert conn['word2'] == 'dog'
    
    def test_analyze_centrality(self):
        """Test centrality analysis."""
        central = self.graph.analyze_concept_centrality(limit=10)
        
        assert isinstance(central, list)
        assert len(central) <= 10
        
        if central:
            # Results should be sorted by degree (descending)
            degrees = [c['degree'] for c in central]
            assert degrees == sorted(degrees, reverse=True)
            
            # First result should have proper structure
            assert 'concept' in central[0]
            assert 'language' in central[0]
            assert 'degree' in central[0]
    
    @classmethod
    def teardown_class(cls):
        """Cleanup: Close connection."""
        if hasattr(cls, 'graph'):
            cls.graph.close()


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])

