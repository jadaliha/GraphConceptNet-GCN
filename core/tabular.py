"""
Tabular (SQL-based) interface for ConceptNet database using DuckDB.

This module provides complete ConceptNet functionality using pure SQL queries.
All graph operations are implemented using RECURSIVE CTEs and standard SQL.
"""

import duckdb
from pathlib import Path
from typing import List, Dict, Any, Optional
from contextlib import contextmanager


@contextmanager
def connect_conceptnet(db_path: str = "conceptnet.db"):
    """
    Context manager for connecting to ConceptNet database.
    
    Usage:
        with connect_conceptnet() as con:
            result = con.execute("SELECT * FROM ...").fetchall()
    
    Args:
        db_path: Path to conceptnet.db file
    
    Yields:
        DuckDB connection object
    """
    db_file = Path(db_path).expanduser().resolve()
    if not db_file.is_file():
        raise FileNotFoundError(f"Database file not found: {db_file}")
    
    con = duckdb.connect()
    try:
        con.execute("INSTALL sqlite")
        con.execute("LOAD sqlite")
        con.execute(f"ATTACH '{db_file}' AS cn (TYPE sqlite)")
        yield con
    finally:
        con.close()


class ConceptNetTabular:
    """
    Complete ConceptNet interface using pure SQL queries.
    
    All methods are implemented using standard SQL including RECURSIVE CTEs
    for graph operations like shortest path finding.
    
    Example:
        db = ConceptNetTabular()
        synonyms = db.get_synonyms("happy")
        path = db.find_shortest_path("cat", "pet")
    """
    
    # ConceptNet table names (shared constant for parent and child classes)
    CONCEPTNET_TABLES = ['relation', 'language', 'label', 'concept', 'edge']
    
    def __init__(self, db_path: str = "conceptnet.db", verbose: bool = False):
        """
        Initialize ConceptNet database connection.
        
        Args:
            db_path: Path to conceptnet.db file
            verbose: If True, print progress messages
        """
        self.db_path = Path(db_path).expanduser().resolve()
        if not self.db_path.is_file():
            raise FileNotFoundError(f"Database file not found: {self.db_path}")
        self.verbose = verbose
        self._connection = None  # Subclasses can set persistent connection here
    
    def _log(self, message: str, end: str = "\n"):
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(message, end=end, flush=True)
    
    def load_data(self):
        """
        Load ConceptNet data (attach SQLite database).
        
        This is used by subclasses that maintain persistent connections.
        For the base class, this is a no-op since it uses context managers.
        """
        if self._connection:
            self._log("Loading ConceptNet data...")
            try:
                self._connection.execute("INSTALL sqlite")
                self._connection.execute("LOAD sqlite")
            except Exception as e:
                self._log(f"  ⚠️  SQLite extension setup: {e}")
            
            self._connection.execute(f"ATTACH '{self.db_path}' AS cn (TYPE sqlite)")
            self._log("  ✓ Database attached")
    
    def _execute(self, query: str, params: Optional[tuple] = None) -> List[tuple]:
        """
        Execute a query and return results.
        
        Uses persistent connection if available (set by subclass),
        otherwise creates a temporary connection via context manager.
        """
        if self._connection:
            # Use persistent connection (e.g., for graph operations)
            if params:
                return self._connection.execute(query, params).fetchall()
            else:
                return self._connection.execute(query).fetchall()
        else:
            # Use temporary connection (default behavior)
            with connect_conceptnet(str(self.db_path)) as con:
                if params:
                    result = con.execute(query, params).fetchall()
                else:
                    result = con.execute(query).fetchall()
            return result
    
    def execute(self, query: str, params: Optional[tuple] = None) -> List[tuple]:
        """
        Execute raw SQL query on the database.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            List of result tuples
        """
        return self._execute(query, params)
    
    def get_all_relations(self) -> List[str]:
        """
        Get list of all relation types in ConceptNet.
        
        Returns:
            List of relation names
        """
        query = "SELECT name FROM cn.relation ORDER BY name"
        results = self._execute(query)
        return [row[0] for row in results]
    
    def get_all_languages(self) -> List[str]:
        """
        Get list of all language codes in ConceptNet.
        
        Returns:
            List of language codes
        """
        query = "SELECT name FROM cn.language ORDER BY name"
        results = self._execute(query)
        return [row[0] for row in results]
    
    def get_concepts_for_word(
        self, 
        word: str, 
        language: str = "en",
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get all concepts for a given word in a specific language.
        
        Args:
            word: The word to search for
            language: Language code (default: "en")
            limit: Maximum number of results (default: 100)
        
        Returns:
            List of dictionaries with concept information
        """
        query = """
            SELECT 
                c.id,
                l.text,
                c.sense_label,
                lang.name as language
            FROM cn.concept c
            JOIN cn.label l ON c.label_id = l.id
            JOIN cn.language lang ON l.language_id = lang.id
            WHERE l.text = ? AND lang.name = ?
            LIMIT ?
        """
        results = self._execute(query, (word, language, limit))
        
        return [
            {
                "id": row[0],
                "text": row[1],
                "sense": row[2] if row[2] else None,
                "language": row[3]
            }
            for row in results
        ]
    
    def get_edges_for_word(
        self,
        word: str,
        language: str = "en",
        relation: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get all edges (relationships) involving a word.
        
        Args:
            word: The word to search for
            language: Language code (default: "en")
            relation: Optional relation type filter
            limit: Maximum number of results (default: 100)
        
        Returns:
            List of dictionaries with edge information
        """
        query = """
            SELECT 
                r.name as relation,
                l_start.text as start_text,
                l_end.text as end_text,
                lang_start.name as start_lang,
                lang_end.name as end_lang,
                e.etc as metadata
            FROM cn.edge e
            JOIN cn.relation r ON e.relation_id = r.id
            JOIN cn.concept c_start ON e.start_id = c_start.id
            JOIN cn.concept c_end ON e.end_id = c_end.id
            JOIN cn.label l_start ON c_start.label_id = l_start.id
            JOIN cn.label l_end ON c_end.label_id = l_end.id
            JOIN cn.language lang_start ON l_start.language_id = lang_start.id
            JOIN cn.language lang_end ON l_end.language_id = lang_end.id
            WHERE (l_start.text = ? OR l_end.text = ?)
              AND (lang_start.name = ? OR lang_end.name = ?)
        """
        
        params = [word, word, language, language]
        
        if relation:
            query += " AND r.name = ?"
            params.append(relation)
        
        query += f" LIMIT {limit}"
        
        results = self._execute(query, tuple(params))
        
        return [
            {
                "relation": row[0],
                "start": row[1],
                "end": row[2],
                "start_language": row[3],
                "end_language": row[4],
                "metadata": row[5]
            }
            for row in results
        ]
    
    def get_related_words(
        self,
        word: str,
        relation: str,
        language: str = "en",
        limit: int = 100
    ) -> List[str]:
        """
        Get words related to a given word by a specific relation.
        
        Args:
            word: The word to search for
            relation: Relation type (e.g., "synonym", "antonym", "is_a")
            language: Language code (default: "en")
            limit: Maximum number of results (default: 100)
        
        Returns:
            List of related words
        """
        query = """
            SELECT DISTINCT
                l_end.text as related_word
            FROM cn.edge e
            JOIN cn.relation r ON e.relation_id = r.id
            JOIN cn.concept c_start ON e.start_id = c_start.id
            JOIN cn.concept c_end ON e.end_id = c_end.id
            JOIN cn.label l_start ON c_start.label_id = l_start.id
            JOIN cn.label l_end ON c_end.label_id = l_end.id
            JOIN cn.language lang_start ON l_start.language_id = lang_start.id
            JOIN cn.language lang_end ON l_end.language_id = lang_end.id
            WHERE r.name = ?
              AND l_start.text = ?
              AND lang_start.name = ?
              AND lang_end.name = ?
            LIMIT ?
        """
        results = self._execute(query, (relation, word, language, language, limit))
        return [row[0] for row in results]
    
    def find_shortest_path(
        self,
        start_word: str,
        end_word: str,
        language: str = 'en',
        max_depth: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Find shortest path between two concepts using RECURSIVE CTE.
        
        This is a pure SQL implementation using recursive common table expressions.
        
        Args:
            start_word: Starting concept text
            end_word: Target concept text
            language: Language code
            max_depth: Maximum path length to search (default: 6)
            
        Returns:
            List of path dictionaries with keys: 'path', 'relations', 'length'
        """
        self._log(f"Finding shortest path: '{start_word}' → '{end_word}' (max depth: {max_depth})")
        
        query = f"""
            WITH RECURSIVE paths(
                start_id, end_id, path_concepts, path_relations, 
                path_ids, path_length, end_reached
            ) AS (
                -- Base case: Direct edges from start concept
                SELECT 
                    e.start_id,
                    e.end_id,
                    [l_start.text, l_end.text] as path_concepts,
                    [r.name] as path_relations,
                    [c_start.id, c_end.id] as path_ids,
                    1 as path_length,
                    (l_end.text = '{end_word}' AND lang_end.name = '{language}') as end_reached
                FROM cn.edge e
                JOIN cn.relation r ON e.relation_id = r.id
                JOIN cn.concept c_start ON e.start_id = c_start.id
                JOIN cn.concept c_end ON e.end_id = c_end.id
                JOIN cn.label l_start ON c_start.label_id = l_start.id
                JOIN cn.label l_end ON c_end.label_id = l_end.id
                JOIN cn.language lang_start ON l_start.language_id = lang_start.id
                JOIN cn.language lang_end ON l_end.language_id = lang_end.id
                WHERE l_start.text = '{start_word}' 
                  AND lang_start.name = '{language}'
                
                UNION ALL
                
                -- Recursive case: Extend paths by one edge
                SELECT 
                    paths.start_id,
                    e.end_id,
                    list_append(paths.path_concepts, l_end.text) as path_concepts,
                    list_append(paths.path_relations, r.name) as path_relations,
                    list_append(paths.path_ids, c_end.id) as path_ids,
                    paths.path_length + 1 as path_length,
                    CAST(CASE WHEN l_end.text = '{end_word}' AND lang_end.name = '{language}' 
                         THEN 1 ELSE 0 END AS BOOLEAN) as end_reached
                FROM paths
                JOIN cn.edge e ON paths.end_id = e.start_id
                JOIN cn.relation r ON e.relation_id = r.id
                JOIN cn.concept c_end ON e.end_id = c_end.id
                JOIN cn.label l_end ON c_end.label_id = l_end.id
                JOIN cn.language lang_end ON l_end.language_id = lang_end.id
                WHERE NOT list_contains(paths.path_ids, c_end.id)  -- Prevent cycles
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
        
        try:
            results = self._execute(query)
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
        except Exception as e:
            self._log(f"Error finding path: {e}")
            return []
    
    def find_related_concepts(
        self,
        word: str,
        relation_type: Optional[str] = None,
        language: str = 'en',
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Find concepts related to a given word using SQL.
        
        Args:
            word: Concept text to search from
            relation_type: Optional relation filter (e.g., 'synonym', 'is_a')
            language: Language code
            limit: Maximum results
            
        Returns:
            List of related concepts with relation info and weight
        """
        query = """
            SELECT 
                l_start.text as from_concept,
                r.name as relation,
                l_end.text as to_concept,
                CAST(json_extract(e.etc, '$.weight') AS DOUBLE) as weight
            FROM cn.edge e
            JOIN cn.relation r ON e.relation_id = r.id
            JOIN cn.concept c_start ON e.start_id = c_start.id
            JOIN cn.concept c_end ON e.end_id = c_end.id
            JOIN cn.label l_start ON c_start.label_id = l_start.id
            JOIN cn.label l_end ON c_end.label_id = l_end.id
            JOIN cn.language lang_start ON l_start.language_id = lang_start.id
            JOIN cn.language lang_end ON l_end.language_id = lang_end.id
            WHERE l_start.text = ?
              AND lang_start.name = ?
              AND lang_end.name = ?
        """
        
        params = [word, language, language]
        
        if relation_type:
            query += " AND r.name = ?"
            params.append(relation_type)
        
        query += " ORDER BY weight DESC LIMIT ?"
        params.append(limit)
        
        results = self._execute(query, tuple(params))
        
        return [
            {
                "from_concept": row[0],
                "relation": row[1],
                "to_concept": row[2],
                "weight": row[3] if row[3] is not None else 1.0
            }
            for row in results
        ]
    
    def find_common_connections(
        self,
        word1: str,
        word2: str,
        language: str = 'en',
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find concepts that connect two words via 2-hop paths using SQL.
        
        Args:
            word1: First word
            word2: Second word
            language: Language code (default: "en")
            limit: Maximum results (default: 10)
            
        Returns:
            List of connecting paths
        """
        query = """
            SELECT 
                l1.text as word1,
                r1.name as relation1,
                l_middle.text as connecting_word,
                r2.name as relation2,
                l2.text as word2
            FROM cn.edge e1
            JOIN cn.edge e2 ON e1.end_id = e2.start_id
            JOIN cn.relation r1 ON e1.relation_id = r1.id
            JOIN cn.relation r2 ON e2.relation_id = r2.id
            JOIN cn.concept c1 ON e1.start_id = c1.id
            JOIN cn.concept c_middle ON e1.end_id = c_middle.id
            JOIN cn.concept c2 ON e2.end_id = c2.id
            JOIN cn.label l1 ON c1.label_id = l1.id
            JOIN cn.label l_middle ON c_middle.label_id = l_middle.id
            JOIN cn.label l2 ON c2.label_id = l2.id
            JOIN cn.language lang1 ON l1.language_id = lang1.id
            JOIN cn.language lang_middle ON l_middle.language_id = lang_middle.id
            JOIN cn.language lang2 ON l2.language_id = lang2.id
            WHERE l1.text = ?
              AND l2.text = ?
              AND lang1.name = ?
              AND lang2.name = ?
              AND lang_middle.name = ?
            LIMIT ?
        """
        results = self._execute(query, (word1, word2, language, language, language, limit))
        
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
    
    def analyze_concept_centrality(
        self,
        language: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Find most connected (central) concepts using SQL aggregation.
        
        Args:
            language: Optional language filter
            limit: Number of top concepts to return
            
        Returns:
            List of concepts with connection counts
        """
        query = """
            SELECT 
                l.text as concept,
                lang.name as language,
                COUNT(*) as degree
            FROM cn.concept c
            JOIN cn.label l ON c.label_id = l.id
            JOIN cn.language lang ON l.language_id = lang.id
            JOIN cn.edge e ON (c.id = e.start_id OR c.id = e.end_id)
        """
        
        params = []
        if language:
            query += " WHERE lang.name = ?"
            params.append(language)
        
        query += """
            GROUP BY l.text, lang.name
            ORDER BY degree DESC
            LIMIT ?
        """
        params.append(limit)
        
        results = self._execute(query, tuple(params) if params else None)
        
        return [
            {
                "concept": row[0],
                "language": row[1],
                "degree": row[2]
            }
            for row in results
        ]
    
    def get_synonyms(self, word: str, language: str = "en", limit: int = 50) -> List[str]:
        """Get synonyms for a word."""
        return self.get_related_words(word, "synonym", language, limit)
    
    def get_antonyms(self, word: str, language: str = "en", limit: int = 50) -> List[str]:
        """Get antonyms for a word."""
        return self.get_related_words(word, "antonym", language, limit)
    
    def get_hypernyms(self, word: str, language: str = "en", limit: int = 50) -> List[str]:
        """Get hypernyms (categories) for a word. e.g., 'cat' is_a 'animal'"""
        return self.get_related_words(word, "is_a", language, limit)
    
    def get_hyponyms(self, word: str, language: str = "en", limit: int = 50) -> List[str]:
        """Get hyponyms (specific instances) for a word."""
        query = """
            SELECT DISTINCT
                l_start.text as hyponym
            FROM cn.edge e
            JOIN cn.relation r ON e.relation_id = r.id
            JOIN cn.concept c_start ON e.start_id = c_start.id
            JOIN cn.concept c_end ON e.end_id = c_end.id
            JOIN cn.label l_start ON c_start.label_id = l_start.id
            JOIN cn.label l_end ON c_end.label_id = l_end.id
            JOIN cn.language lang_start ON l_start.language_id = lang_start.id
            JOIN cn.language lang_end ON l_end.language_id = lang_end.id
            WHERE r.name = 'is_a'
              AND l_end.text = ?
              AND lang_start.name = ?
              AND lang_end.name = ?
            LIMIT ?
        """
        results = self._execute(query, (word, language, language, limit))
        return [row[0] for row in results]
    
    def get_statistics(self) -> Dict[str, int]:
        """
        Get database statistics.
        
        Returns:
            Dictionary with table names and row counts
        """
        stats = {}
        
        for table in self.CONCEPTNET_TABLES:
            query = f"SELECT COUNT(*) FROM cn.{table}"
            result = self._execute(query)
            stats[table] = result[0][0] if result else 0
        
        return stats
    
    def close(self):
        """Close database connection (for compatibility with graph mode)."""
        pass  # Connections are managed via context manager


# Keep old name for backwards compatibility
ConceptNetDB = ConceptNetTabular
