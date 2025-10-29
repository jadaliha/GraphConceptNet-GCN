"""
Graph-based ConceptNet interface with unified API.

Usage:
    from conceptnet import conceptnet_graph as conceptnet
    
    conceptnet.load('en')
    connections = conceptnet.find_common_connections('cat', 'dog')
    path = conceptnet.find_shortest_path('cat', 'pet')
"""

from typing import Optional, List, Dict, Any
from .core.graph import ConceptNetGraph


# Global instance (ConceptNetGraph inherits from ConceptNetTabular)
_graph_instance: Optional[ConceptNetGraph] = None
_language: str = 'en'


def load(
    language: str = 'en',
    db_path: str = 'conceptnet.db',
    use_memory: bool = True,
    verbose: bool = False
):
    """
    Load ConceptNet database with graph capabilities.
    
    Args:
        language: Language code to filter (e.g., 'en', 'fr', 'de')
        db_path: Path to conceptnet.db file
        use_memory: Load data into memory for better performance
        verbose: Print progress messages
    """
    global _graph_instance, _language
    _language = language
    
    # Initialize graph (which inherits from ConceptNetTabular)
    _graph_instance = ConceptNetGraph(
        db_path=db_path,
        use_memory=use_memory,
        verbose=verbose
    )
    _graph_instance.connect()
    _graph_instance.load_data()
    _graph_instance.create_property_graph(language_filter=language)
    
    if not verbose:
        print(f"✓ ConceptNet loaded (graph mode, language: {language})")


def _ensure_loaded():
    """Ensure database is loaded."""
    if _graph_instance is None:
        raise RuntimeError("ConceptNet not loaded. Call load() first.")


def get_db() -> ConceptNetGraph:
    """
    Get graph instance (which also provides SQL access via inheritance).
    
    Returns:
        ConceptNetGraph instance (inherits from ConceptNetTabular)
    """
    _ensure_loaded()
    return _graph_instance


def find_shortest_path(
    start_word: str,
    end_word: str,
    language: Optional[str] = None,
    max_depth: int = 6
) -> List[Dict[str, Any]]:
    """
    Find shortest path between two concepts.
    
    Args:
        start_word: Starting concept
        end_word: Target concept
        language: Language code (uses default if not specified)
        max_depth: Maximum path length
        
    Returns:
        List of path dictionaries
    """
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.find_shortest_path(start_word, end_word, lang, max_depth)


def find_common_connections(
    word1: str,
    word2: str,
    language: Optional[str] = None,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Find concepts that connect two words.
    
    Args:
        word1: First word
        word2: Second word
        language: Language code (uses default if not specified)
        limit: Maximum results
        
    Returns:
        List of connection dictionaries
    """
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.find_common_connections(word1, word2, lang, limit)


def find_related_concepts(
    word: str,
    relation_type: Optional[str] = None,
    language: Optional[str] = None,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """
    Find related concepts.
    
    Args:
        word: Word to search for
        relation_type: Optional relation filter
        language: Language code (uses default if not specified)
        limit: Maximum results
        
    Returns:
        List of related concepts
    """
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.find_related_concepts(word, relation_type, lang, limit)


def analyze_concept_centrality(
    language: Optional[str] = None,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """
    Find most connected concepts.
    
    Args:
        language: Language code (uses default if not specified)
        limit: Number of results
        
    Returns:
        List of concepts with connection counts
    """
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.analyze_concept_centrality(lang, limit)


def get_related_words(
    word: str,
    relation: str,
    language: Optional[str] = None,
    limit: int = 100
) -> List[str]:
    """
    Get words related by a specific relation.
    
    Args:
        word: Word to search for
        relation: Relation type
        language: Language code (uses default if not specified)
        limit: Maximum results
        
    Returns:
        List of related words
    """
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.get_related_words(word, relation, lang, limit)


def get_synonyms(
    word: str,
    language: Optional[str] = None,
    limit: int = 50
) -> List[str]:
    """Get synonyms for a word."""
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.get_synonyms(word, lang, limit)


def get_antonyms(
    word: str,
    language: Optional[str] = None,
    limit: int = 50
) -> List[str]:
    """Get antonyms for a word."""
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.get_antonyms(word, lang, limit)


def get_concepts_for_word(
    word: str,
    language: Optional[str] = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Get all concepts for a word."""
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.get_concepts_for_word(word, lang, limit)


def get_edges_for_word(
    word: str,
    language: Optional[str] = None,
    relation: Optional[str] = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Get all edges involving a word."""
    _ensure_loaded()
    lang = language or _language
    return _graph_instance.get_edges_for_word(word, lang, relation, limit)


def execute(query: str, params: Optional[tuple] = None) -> List[tuple]:
    """
    Execute raw SQL query.
    
    Args:
        query: SQL query string
        params: Optional query parameters
        
    Returns:
        Query results
    """
    _ensure_loaded()
    return _graph_instance.execute(query, params)


def close():
    """Close database connections."""
    if _graph_instance:
        _graph_instance.close()


__all__ = [
    'load',
    'get_db',
    'find_shortest_path',
    'find_common_connections',
    'find_related_concepts',
    'analyze_concept_centrality',
    'get_related_words',
    'get_synonyms',
    'get_antonyms',
    'get_concepts_for_word',
    'get_edges_for_word',
    'execute',
    'close'
]

