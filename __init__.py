"""
ConceptNet Python Package

A clean, unified interface for querying ConceptNet knowledge graph using DuckDB.

Two modes of operation:
1. Tabular mode - Fast SQL queries without graph features
2. Graph mode - Full graph capabilities with path finding and pattern matching

Usage:

    # Tabular mode (SQL only, faster for simple queries)
    from conceptnet import conceptnet_tabular as conceptnet
    conceptnet.load('en')
    relations = conceptnet.get_db().get_all_relations()
    connections = conceptnet.find_common_connections('cat', 'dog')
    
    # Graph mode (includes graph algorithms)
    from conceptnet import conceptnet_graph as conceptnet
    conceptnet.load('en')
    path = conceptnet.find_shortest_path('cat', 'pet')
    connections = conceptnet.find_common_connections('cat', 'dog')
    
    # Both modes support raw SQL
    results = conceptnet.execute("SELECT * FROM cn.relation LIMIT 10")
"""

__version__ = '1.0.0'
__author__ = 'ConceptNet Toolkit'

from . import conceptnet_tabular
from . import conceptnet_graph
from .core import ConceptNetTabular, ConceptNetDB, ConceptNetGraph

__all__ = [
    'conceptnet_tabular',
    'conceptnet_graph',
    'ConceptNetTabular',
    'ConceptNetDB',  # Backwards compatibility alias
    'ConceptNetGraph',
]

