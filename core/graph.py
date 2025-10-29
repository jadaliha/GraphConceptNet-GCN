"""
Graph-based interface for ConceptNet database using DuckDB PGQ extension.

This module extends ConceptNetTabular with graph-specific optimizations using DuckPGQ.
If graph operations fail, they automatically fall back to SQL implementations.
"""

import duckdb
from pathlib import Path
import time
from typing import List, Dict, Any, Optional
from .tabular import ConceptNetTabular


class ConceptNetGraph(ConceptNetTabular):
    """
    ConceptNet Property Graph using DuckPGQ with automatic SQL fallback.
    
    Inherits from ConceptNetTabular and overrides methods with graph-optimized
    implementations using DuckPGQ. If a graph operation fails, it automatically
    falls back to the SQL implementation from the parent class.
    
    Models ConceptNet as a property graph where:
    - Vertices (nodes) = Concepts with properties (text, language, sense)
    - Edges = Relationships between concepts with properties (relation type, weight, metadata)
    
    DuckPGQ Features (when available):
    - SQL/PGQ syntax (SQL:2023 standard)
    - Built-in shortest path algorithms
    - Graph pattern matching (MATCH queries)
    - Graph algorithms: PageRank, clustering coefficient
    
    Reference: https://duckdb.org/community_extensions/extensions/duckpgq
    """
    
    def __init__(self, db_path: str = "conceptnet.db", use_memory: bool = True, verbose: bool = False):
        """
        Initialize ConceptNet Graph Database.
        
        Args:
            db_path: Path to conceptnet.db SQLite file
            use_memory: If True, load into memory for better performance
            verbose: If True, print progress messages
        """
        # Initialize parent class
        super().__init__(db_path=db_path, verbose=verbose)
        
        # Graph-specific attributes
        self.use_memory = use_memory
        self.con = None  # DuckDB connection for graph operations
        self.graph_created = False
        self.language_filter = None
        self._pgq_available = False
    
    def connect(self):
        """Connect to DuckDB and load DuckPGQ extension."""
        self._log("Initializing DuckDB with PGQ extension...")
        
        if self.use_memory:
            self.con = duckdb.connect(':memory:')
        else:
            self.con = duckdb.connect('conceptnet_graph.duckdb')
        
        # Set persistent connection for parent class to use
        self._connection = self.con
        
        # Install and load PGQ extension
        try:
            self._log("  Installing DuckPGQ extension...", end=" ")
            self.con.execute("INSTALL duckpgq FROM community")
            self._log("✓")
        except Exception as e:
            self._log(f"\n  ⚠️  Installation skipped (may already be installed)")
        
        try:
            self._log("  Loading DuckPGQ extension...", end=" ")
            self.con.execute("LOAD duckpgq")
            self._pgq_available = True
            self._log("✓")
        except Exception as e:
            self._log(f"✗\n  ⚠️  PGQ extension not available, will use SQL fallback: {e}")
            self._pgq_available = False
        
        if self._pgq_available:
            self._log("✓ DuckPGQ loaded successfully")
        else:
            self._log("ℹ️  Using SQL mode (PGQ not available)")
    
    def load_data(self):
        """Load ConceptNet data into DuckDB with optional in-memory loading."""
        if not self.con:
            raise RuntimeError("Not connected. Call connect() first.")
        
        if self.use_memory:
            # Load from SQLite into memory (creates tables without cn. prefix)
            self._log("\nLoading ConceptNet data into memory...")
            
            for table in self.CONCEPTNET_TABLES:
                self._log(f"  Loading {table}...", end=" ")
                start = time.time()
                
                self.con.execute(f"""
                    CREATE TABLE {table} AS 
                    SELECT * FROM sqlite_scan('{self.db_path}', '{table}')
                """)
                
                count = self.con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                elapsed = time.time() - start
                self._log(f"✓ {count:,} rows ({elapsed:.2f}s)")
            
            # Create cn schema with views pointing to the in-memory tables
            # This allows parent queries with cn. prefix to work
            self._log("  Creating cn. schema for compatibility...", end=" ")
            self.con.execute("CREATE SCHEMA IF NOT EXISTS cn")
            for table in self.CONCEPTNET_TABLES:
                self.con.execute(f"CREATE OR REPLACE VIEW cn.{table} AS SELECT * FROM main.{table}")
            self._log("✓")
        else:
            # Use parent's load_data to attach SQLite database
            super().load_data()
            
            # Create views WITHOUT cn prefix for graph operations
            self._log("  Creating views for graph operations...", end=" ")
            for table in self.CONCEPTNET_TABLES:
                self.con.execute(f"CREATE OR REPLACE VIEW {table} AS SELECT * FROM cn.{table}")
            self._log("✓")
    
    def create_property_graph(self, language_filter: Optional[str] = None):
        """
        Create a property graph from ConceptNet data.
        
        This is required for graph-specific operations. If it fails, methods
        will automatically fall back to SQL implementations.
        
        Args:
            language_filter: If specified, only include concepts from this language (e.g., 'en')
        """
        if not self._pgq_available:
            self._log("⚠️  PGQ not available, skipping graph creation. Will use SQL fallback.")
            self.language_filter = language_filter
            return
        
        self.language_filter = language_filter
        self._log(f"\nCreating Property Graph{f' (language: {language_filter})' if language_filter else ''}...")
        
        try:
            # Step 1: Create vertex table (concepts with properties)
            self._log("  Creating vertex table (concepts)...", end=" ")
            start = time.time()
            
            vertex_query = """
                CREATE TABLE concept_vertices AS
                SELECT 
                    c.id as concept_id,
                    l.text as concept_text,
                    c.sense_label,
                    lang.name as language
                FROM concept c
                JOIN label l ON c.label_id = l.id
                JOIN language lang ON l.language_id = lang.id
            """
            
            if language_filter:
                vertex_query += f" WHERE lang.name = '{language_filter}'"
            
            self.con.execute(vertex_query)
            vertex_count = self.con.execute("SELECT COUNT(*) FROM concept_vertices").fetchone()[0]
            elapsed = time.time() - start
            self._log(f"✓ {vertex_count:,} vertices ({elapsed:.2f}s)")
            
            # Step 2: Create edge table (relationships with properties)
            self._log("  Creating edge table (relationships)...", end=" ")
            start = time.time()
            
            edge_query = """
                CREATE TABLE concept_edges AS
                SELECT 
                    e.id as edge_id,
                    e.start_id,
                    e.end_id,
                    r.name as relation_type,
                    CAST(json_extract(e.etc, '$.weight') AS DOUBLE) as weight,
                    e.etc as metadata
                FROM edge e
                JOIN relation r ON e.relation_id = r.id
            """
            
            if language_filter:
                edge_query += f"""
                    WHERE e.start_id IN (SELECT concept_id FROM concept_vertices)
                      AND e.end_id IN (SELECT concept_id FROM concept_vertices)
                """
            
            self.con.execute(edge_query)
            edge_count = self.con.execute("SELECT COUNT(*) FROM concept_edges").fetchone()[0]
            elapsed = time.time() - start
            self._log(f"✓ {edge_count:,} edges ({elapsed:.2f}s)")
            
            # Step 3: Create property graph using SQL/PGQ
            self._log("  Registering property graph...", end=" ")
            start = time.time()
            
            self.con.execute("""
                CREATE PROPERTY GRAPH conceptnet_graph
                VERTEX TABLES (
                    concept_vertices LABEL Concept
                )
                EDGE TABLES (
                    concept_edges
                    SOURCE KEY (start_id) REFERENCES concept_vertices (concept_id)
                    DESTINATION KEY (end_id) REFERENCES concept_vertices (concept_id)
                    LABEL relates_to
                )
            """)
            elapsed = time.time() - start
            self._log(f"✓ ({elapsed:.2f}s)")
            self.graph_created = True
            
            self._log(f"\n✓ Property Graph Created:")
            self._log(f"  • Vertices: {vertex_count:,}")
            self._log(f"  • Edges: {edge_count:,}")
            
        except Exception as e:
            self._log(f"✗\n  ⚠️  Graph creation failed: {e}")
            self._log("  Will use SQL fallback for operations")
            self.graph_created = False
    
    
    def find_shortest_path(
        self,
        start_word: str,
        end_word: str,
        language: str = 'en',
        max_depth: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Find shortest path using graph methods with automatic SQL fallback.
        
        Tries DuckPGQ graph queries first, falls back to recursive CTE if needed.
        
        Args:
            start_word: Starting concept text
            end_word: Target concept text
            language: Language code
            max_depth: Maximum path length to search
            
        Returns:
            List of path dictionaries with keys: 'path', 'relations', 'length'
        """
        if not self.graph_created or not self._pgq_available:
            # Fall back to SQL implementation
            self._log("  → Using SQL fallback for shortest path")
            return super().find_shortest_path(start_word, end_word, language, max_depth)
        
        # Try graph-based approach
        try:
            return self._find_shortest_path_graph(start_word, end_word, language, max_depth)
        except Exception as e:
            self._log(f"  ⚠️  Graph method failed: {e}")
            self._log("  → Falling back to SQL implementation")
            return super().find_shortest_path(start_word, end_word, language, max_depth)
    
    def _find_shortest_path_graph(
        self,
        start_word: str,
        end_word: str,
        language: str = 'en',
        max_depth: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Find shortest path using recursive SQL on the graph tables.
        
        This uses the pre-created concept_vertices and concept_edges tables
        for better performance than querying the original tables.
        """
        self._log(f"\nFinding shortest path (graph mode): '{start_word}' → '{end_word}'")
        
        query = f"""
            WITH RECURSIVE paths(
                start_id, end_id, path_concepts, path_relations,
                path_ids, path_length, end_reached
            ) AS (
                -- Base case
                SELECT 
                    e.start_id,
                    e.end_id,
                    [v_start.concept_text, v_end.concept_text] as path_concepts,
                    [e.relation_type] as path_relations,
                    [v_start.concept_id, v_end.concept_id] as path_ids,
                    1 as path_length,
                    (v_end.concept_text = '{end_word}' AND v_end.language = '{language}') as end_reached
                FROM concept_edges e
                JOIN concept_vertices v_start ON e.start_id = v_start.concept_id
                JOIN concept_vertices v_end ON e.end_id = v_end.concept_id
                WHERE v_start.concept_text = '{start_word}'
                  AND v_start.language = '{language}'
                
                UNION ALL
                
                -- Recursive case
                SELECT 
                    paths.start_id,
                    e.end_id,
                    list_append(paths.path_concepts, v_end.concept_text) as path_concepts,
                    list_append(paths.path_relations, e.relation_type) as path_relations,
                    list_append(paths.path_ids, v_end.concept_id) as path_ids,
                    paths.path_length + 1 as path_length,
                    CAST(CASE WHEN v_end.concept_text = '{end_word}' AND v_end.language = '{language}'
                         THEN 1 ELSE 0 END AS BOOLEAN) as end_reached
                FROM paths
                JOIN concept_edges e ON paths.end_id = e.start_id
                JOIN concept_vertices v_end ON e.end_id = v_end.concept_id
                WHERE NOT list_contains(paths.path_ids, v_end.concept_id)
                  AND paths.end_reached = false
                  AND paths.path_length < {max_depth}
            )
            SELECT 
                path_concepts as path,
                path_relations as relations,
                path_length as length
            FROM paths
            WHERE list_contains(path_concepts, '{end_word}')
            ORDER BY path_length
            LIMIT 1
        """
        
        results = self.con.execute(query).fetchall()
        if results:
            path_concepts, path_relations, length = results[0]
            self._log(f"✓ Found path with {length} hops")
            return [{
                'path': path_concepts,
                'relations': path_relations,
                'length': length
            }]
        else:
            self._log(f"✗ No path found within {max_depth} hops")
            return []
    
    def find_related_concepts(
        self,
        word: str,
        relation_type: Optional[str] = None,
        language: str = 'en',
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Find related concepts using graph patterns with SQL fallback.
        
        Args:
            word: Concept text to search from
            relation_type: Optional relation filter
            language: Language code
            limit: Maximum results
            
        Returns:
            List of related concepts
        """
        if not self.graph_created or not self._pgq_available:
            # Fall back to SQL
            return super().find_related_concepts(word, relation_type, language, limit)
        
        try:
            # Try graph table query (faster)
            relation_filter = f"AND e.relation_type = '{relation_type}'" if relation_type else ""
            
            query = f"""
                SELECT *
                FROM GRAPH_TABLE(conceptnet_graph
                    MATCH 
                        (src:Concept WHERE src.concept_text = '{word}' AND src.language = '{language}')
                        -[e:relates_to WHERE 1=1 {relation_filter}]->
                        (related:Concept)
                    COLUMNS (
                        src.concept_text as from_concept,
                        e.relation_type as relation,
                        related.concept_text as to_concept,
                        e.weight as weight
                    )
                )
                ORDER BY weight DESC
                LIMIT {limit}
            """
            
            results = self.con.execute(query).fetchall()
            return [
                {
                    "from_concept": row[0],
                    "relation": row[1],
                    "to_concept": row[2],
                    "weight": row[3] if row[3] is not None else 1.0
                }
                for row in results
            ]
        except Exception as e:
            self._log(f"  ⚠️  Graph query failed: {e}, using SQL fallback")
            return super().find_related_concepts(word, relation_type, language, limit)
    
    def find_common_connections(
        self,
        word1: str,
        word2: str,
        language: str = 'en',
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find common connections using graph patterns with SQL fallback.
        
        Args:
            word1: First word
            word2: Second word
            language: Language code
            limit: Maximum results
            
        Returns:
            List of connecting concepts
        """
        if not self.graph_created or not self._pgq_available:
            # Fall back to SQL
            return super().find_common_connections(word1, word2, language, limit)
        
        try:
            # Try graph pattern matching
            query = f"""
                SELECT *
                FROM GRAPH_TABLE(conceptnet_graph
                    MATCH 
                        (c1:Concept WHERE c1.concept_text = '{word1}' AND c1.language = '{language}')
                        -[e1:relates_to]->
                        (middle:Concept)
                        -[e2:relates_to]->
                        (c2:Concept WHERE c2.concept_text = '{word2}' AND c2.language = '{language}')
                    COLUMNS (
                        c1.concept_text as concept1,
                        e1.relation_type as relation1,
                        middle.concept_text as connecting_concept,
                        e2.relation_type as relation2,
                        c2.concept_text as concept2
                    )
                )
                LIMIT {limit}
            """
            
            results = self.con.execute(query).fetchall()
            return [
                {
                    "word1": row[0],
                    "relation1": row[1],
                    "connecting_word": row[2],
                    "relation2": row[3],
                    "word2": row[4]
                }
                for row in results
            ]
        except Exception as e:
            self._log(f"  ⚠️  Graph query failed: {e}, using SQL fallback")
            return super().find_common_connections(word1, word2, language, limit)
    
    def analyze_concept_centrality(
        self,
        language: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Analyze centrality using graph tables with SQL fallback.
        
        Args:
            language: Optional language filter
            limit: Number of results
            
        Returns:
            List of concepts with connection counts
        """
        if not self.graph_created or not self._pgq_available:
            # Fall back to SQL
            return super().analyze_concept_centrality(language, limit)
        
        try:
            # Use graph tables for better performance
            lang_filter = f"WHERE v.language = '{language}'" if language else ""
            
            query = f"""
                SELECT 
                    v.concept_text as concept,
                    v.language as language,
                    COUNT(*) as degree
                FROM concept_vertices v
                JOIN concept_edges e ON (v.concept_id = e.start_id OR v.concept_id = e.end_id)
                {lang_filter}
                GROUP BY v.concept_text, v.language
                ORDER BY degree DESC
                LIMIT {limit}
            """
            
            results = self.con.execute(query).fetchall()
            return [
                {
                    "concept": row[0],
                    "language": row[1],
                    "degree": row[2]
                }
                for row in results
            ]
        except Exception as e:
            self._log(f"  ⚠️  Graph query failed: {e}, using SQL fallback")
            return super().analyze_concept_centrality(language, limit)
    
    
    def close(self):
        """Close database connection."""
        if self.con:
            self.con.close()
            self._connection = None  # Clear parent's connection reference
            self._log("\n✓ Connection closed")
