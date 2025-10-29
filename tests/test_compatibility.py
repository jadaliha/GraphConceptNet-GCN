"""
Test compatibility between conceptnet_tabular and conceptnet_graph implementations.

This test suite ensures that both implementations provide consistent results
and can be used as drop-in replacements for each other.

Note: ConceptNetGraph now inherits from ConceptNetTabular, so many methods
should produce identical results.
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from conceptnet import conceptnet_tabular, conceptnet_graph
from conceptnet.core import ConceptNetTabular, ConceptNetGraph


class TestBasicCompatibility:
    """Test basic functionality compatibility between tabular and graph modes."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Load both implementations."""
        # Check if database exists
        db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not db_path.exists():
            pytest.skip(f"Database not found at {db_path}")
        
        print("\n" + "="*70)
        print("Setting up ConceptNet - Tabular Mode")
        print("="*70)
        conceptnet_tabular.load('en', db_path=str(db_path), verbose=True)
        
        print("\n" + "="*70)
        print("Setting up ConceptNet - Graph Mode")
        print("="*70)
        conceptnet_graph.load('en', db_path=str(db_path), verbose=True)
        
    def test_get_db_access(self):
        """Test that both provide database access."""
        db_tabular = conceptnet_tabular.get_db()
        db_graph = conceptnet_graph.get_db()
        
        assert db_tabular is not None
        assert db_graph is not None
        
        # Verify inheritance
        assert isinstance(db_tabular, ConceptNetTabular)
        assert isinstance(db_graph, ConceptNetGraph)
        assert isinstance(db_graph, ConceptNetTabular)  # Graph inherits from Tabular
        
        # Both should be able to get relations
        relations_tabular = db_tabular.get_all_relations()
        relations_graph = db_graph.get_all_relations()
        
        assert len(relations_tabular) > 0
        assert len(relations_graph) > 0
        # Graph inherits method, so results should be identical
        assert relations_tabular == relations_graph
        
    def test_sql_execution(self):
        """Test raw SQL execution in both modes."""
        query = "SELECT name FROM cn.relation ORDER BY name LIMIT 5"
        
        results_tabular = conceptnet_tabular.execute(query)
        results_graph = conceptnet_graph.execute(query)
        
        assert len(results_tabular) == 5
        assert len(results_graph) == 5
        assert results_tabular == results_graph
    
    def test_get_synonyms(self):
        """Test synonym retrieval in both modes."""
        word = "happy"
        
        synonyms_tabular = set(conceptnet_tabular.get_synonyms(word, limit=20))
        synonyms_graph = set(conceptnet_graph.get_synonyms(word, limit=20))
        
        assert len(synonyms_tabular) > 0
        assert len(synonyms_graph) > 0
        
        # Results should be identical (same SQL query)
        assert synonyms_tabular == synonyms_graph
        
    def test_get_antonyms(self):
        """Test antonym retrieval in both modes."""
        word = "hot"
        
        antonyms_tabular = set(conceptnet_tabular.get_antonyms(word, limit=20))
        antonyms_graph = set(conceptnet_graph.get_antonyms(word, limit=20))
        
        assert len(antonyms_tabular) > 0
        assert len(antonyms_graph) > 0
        
        # Results should be identical
        assert antonyms_tabular == antonyms_graph
    
    def test_get_related_words(self):
        """Test related word retrieval."""
        word = "cat"
        relation = "is_a"
        
        related_tabular = set(conceptnet_tabular.get_related_words(word, relation, limit=20))
        related_graph = set(conceptnet_graph.get_related_words(word, relation, limit=20))
        
        assert len(related_tabular) > 0
        assert len(related_graph) > 0
        assert related_tabular == related_graph


class TestCommonConnections:
    """Test common connections functionality."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Ensure both implementations are loaded."""
        db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not db_path.exists():
            pytest.skip(f"Database not found at {db_path}")
        
        try:
            conceptnet_tabular.get_db()
        except:
            conceptnet_tabular.load('en', db_path=str(db_path), verbose=True)
        
        try:
            conceptnet_graph.get_db()
        except:
            conceptnet_graph.load('en', db_path=str(db_path), verbose=True)
    
    def test_find_common_connections_structure(self):
        """Test that both return properly structured results."""
        word1, word2 = "cat", "dog"
        
        connections_tabular = conceptnet_tabular.find_common_connections(word1, word2, limit=5)
        connections_graph = conceptnet_graph.find_common_connections(word1, word2, limit=5)
        
        # Both should return lists
        assert isinstance(connections_tabular, list)
        assert isinstance(connections_graph, list)
        
        # If results exist, check structure
        if connections_tabular:
            conn = connections_tabular[0]
            assert 'word1' in conn
            assert 'word2' in conn
            assert 'connecting_word' in conn
            assert 'relation1' in conn
            assert 'relation2' in conn
        
        if connections_graph:
            conn = connections_graph[0]
            assert 'word1' in conn
            assert 'word2' in conn
            assert 'connecting_word' in conn
            assert 'relation1' in conn
            assert 'relation2' in conn
    
    def test_find_common_connections_content(self):
        """Test that connections make sense."""
        word1, word2 = "happy", "sad"
        
        connections_tabular = conceptnet_tabular.find_common_connections(word1, word2, limit=10)
        connections_graph = conceptnet_graph.find_common_connections(word1, word2, limit=10)
        
        # Since Graph inherits from Tabular, if graph mode uses SQL fallback,
        # results should be identical. If graph uses PGQ, results may differ
        # but should have overlap.
        
        # Extract connecting words from both
        tabular_connecting = {c['connecting_word'] for c in connections_tabular}
        graph_connecting = {c['connecting_word'] for c in connections_graph}
        
        # At minimum, both should return valid results
        assert isinstance(connections_tabular, list)
        assert isinstance(connections_graph, list)
        
        # If both have results, there should be some overlap (or they're identical)
        if tabular_connecting and graph_connecting:
            # Either identical (SQL fallback) or significant overlap (PGQ)
            overlap = len(tabular_connecting & graph_connecting)
            total = max(len(tabular_connecting), len(graph_connecting))
            overlap_ratio = overlap / total if total > 0 else 0
            assert overlap_ratio > 0.3, \
                f"Should have significant overlap: {overlap}/{total} = {overlap_ratio:.2%}"


class TestGraphSpecificFeatures:
    """Test features unique to graph mode."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Load graph mode."""
        db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not db_path.exists():
            pytest.skip(f"Database not found at {db_path}")
        
        try:
            conceptnet_graph.get_db()
        except:
            conceptnet_graph.load('en', db_path=str(db_path), verbose=True)
    
    def test_shortest_path(self):
        """Test shortest path finding (graph mode with SQL fallback)."""
        # This works even if PGQ is not available due to fallback
        paths = conceptnet_graph.find_shortest_path('cat', 'pet', max_depth=4)
        
        # Should return a list
        assert isinstance(paths, list)
        
        # If path found, check structure
        if paths:
            path = paths[0]
            assert 'path' in path
            assert 'relations' in path
            assert 'length' in path
            assert isinstance(path['path'], list)
            assert isinstance(path['relations'], list)
            assert path['path'][0] == 'cat'
            assert path['path'][-1] == 'pet'
        
        # Now test that tabular mode also has this method
        paths_tabular = conceptnet_tabular.find_shortest_path('cat', 'pet', max_depth=4)
        assert isinstance(paths_tabular, list)
        
        # Both should find a path (or both find nothing)
        assert (len(paths) > 0) == (len(paths_tabular) > 0)
    
    def test_find_related_concepts(self):
        """Test finding related concepts (available in both modes now)."""
        related_graph = conceptnet_graph.find_related_concepts('happy', relation_type='synonym', limit=10)
        related_tabular = conceptnet_tabular.find_related_concepts('happy', relation_type='synonym', limit=10)
        
        assert isinstance(related_graph, list)
        assert isinstance(related_tabular, list)
        
        # Both should return results
        assert len(related_graph) > 0
        assert len(related_tabular) > 0
        
        # Check structure
        if related_graph:
            rel = related_graph[0]
            assert 'from_concept' in rel
            assert 'relation' in rel
            assert 'to_concept' in rel
            assert 'weight' in rel
            assert rel['from_concept'] == 'happy'
            assert rel['relation'] == 'synonym'
    
    def test_analyze_centrality(self):
        """Test centrality analysis."""
        central = conceptnet_graph.analyze_concept_centrality(limit=10)
        
        assert isinstance(central, list)
        assert len(central) <= 10
        
        if central:
            concept = central[0]
            assert 'concept' in concept
            assert 'language' in concept
            assert 'degree' in concept
            assert concept['degree'] > 0


class TestErrorHandling:
    """Test error handling in both implementations."""
    
    def test_not_loaded_error_tabular(self):
        """Test error when using tabular mode without loading."""
        # Reset module state
        import importlib
        importlib.reload(conceptnet_tabular)
        
        with pytest.raises(RuntimeError, match="not loaded"):
            conceptnet_tabular.get_synonyms("test")
    
    def test_not_loaded_error_graph(self):
        """Test error when using graph mode without loading."""
        # Reset module state
        import importlib
        importlib.reload(conceptnet_graph)
        
        with pytest.raises(RuntimeError, match="not loaded"):
            conceptnet_graph.get_synonyms("test")
    
    def test_invalid_db_path(self):
        """Test error with invalid database path."""
        with pytest.raises(FileNotFoundError):
            conceptnet_tabular.load('en', db_path='nonexistent.db', verbose=True)


class TestDataConsistency:
    """Test data consistency across implementations."""
    
    @classmethod
    def setup_class(cls):
        """Setup: Load both implementations."""
        db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"
        if not db_path.exists():
            pytest.skip(f"Database not found at {db_path}")
        
        try:
            conceptnet_tabular.get_db()
        except:
            conceptnet_tabular.load('en', db_path=str(db_path), verbose=True)
        
        try:
            conceptnet_graph.get_db()
        except:
            conceptnet_graph.load('en', db_path=str(db_path), verbose=True)
    
    def test_concepts_for_word(self):
        """Test concept retrieval consistency."""
        word = "cat"
        
        concepts_tabular = conceptnet_tabular.get_concepts_for_word(word, limit=50)
        concepts_graph = conceptnet_graph.get_db().get_concepts_for_word(word, limit=50)
        
        assert len(concepts_tabular) == len(concepts_graph)
        
        # Compare IDs
        ids_tabular = {c['id'] for c in concepts_tabular}
        ids_graph = {c['id'] for c in concepts_graph}
        assert ids_tabular == ids_graph
    
    def test_edges_for_word(self):
        """Test edge retrieval consistency."""
        word = "happy"
        
        edges_tabular = conceptnet_tabular.get_edges_for_word(word, limit=50)
        edges_graph = conceptnet_graph.get_db().get_edges_for_word(word, limit=50)
        
        # Should have same number of edges
        assert len(edges_tabular) == len(edges_graph)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])

