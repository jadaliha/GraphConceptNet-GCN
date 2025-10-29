# ConceptNet Toolkit - Architecture

## Overview

The ConceptNet toolkit uses an **inheritance-based architecture** where `ConceptNetGraph` inherits from `ConceptNetTabular`, providing automatic SQL fallback for all graph operations.

## Class Hierarchy

```
ConceptNetTabular (base class)
├── Implements ALL 13 methods using pure SQL
├── RECURSIVE CTEs for path finding
├── Standard JOINs for relationship queries
├── GROUP BY for aggregations
└── Works with any DuckDB installation

        ↓ inherits from

ConceptNetGraph (derived class)
├── Inherits ALL 13 methods from ConceptNetTabular
├── Overrides 4 methods with DuckPGQ optimizations:
│   • find_shortest_path()
│   • find_related_concepts()
│   • find_common_connections()
│   • analyze_concept_centrality()
├── Automatic per-method fallback to parent SQL
└── Best performance when PGQ available
```

## Inheritance Verification

```python
>>> from conceptnet.core import ConceptNetTabular, ConceptNetGraph
>>> issubclass(ConceptNetGraph, ConceptNetTabular)
True
```

## Method Implementation Matrix

| Method | ConceptNetTabular | ConceptNetGraph | Fallback |
|--------|-------------------|-----------------|----------|
| `get_all_relations()` | ✅ SQL | ✅ Inherited | N/A |
| `get_all_languages()` | ✅ SQL | ✅ Inherited | N/A |
| `get_concepts_for_word()` | ✅ SQL | ✅ Inherited | N/A |
| `get_edges_for_word()` | ✅ SQL | ✅ Inherited | N/A |
| `get_related_words()` | ✅ SQL | ✅ Inherited | N/A |
| `get_synonyms()` | ✅ SQL | ✅ Inherited | N/A |
| `get_antonyms()` | ✅ SQL | ✅ Inherited | N/A |
| `get_hypernyms()` | ✅ SQL | ✅ Inherited | N/A |
| `get_hyponyms()` | ✅ SQL | ✅ Inherited | N/A |
| `find_shortest_path()` | ✅ RECURSIVE CTE | ✅ Graph CTE → SQL | ✅ Auto |
| `find_related_concepts()` | ✅ JOIN + weight | ✅ GRAPH_TABLE → SQL | ✅ Auto |
| `find_common_connections()` | ✅ 2-hop JOIN | ✅ Pattern → SQL | ✅ Auto |
| `analyze_concept_centrality()` | ✅ GROUP BY | ✅ Graph tables → SQL | ✅ Auto |

Plus: `get_statistics()`, `execute()`, `close()`

## Automatic Fallback Mechanism

### How It Works

Each overridden method in `ConceptNetGraph` implements a three-tier fallback:

```python
def find_shortest_path(self, start, end, language='en', max_depth=6):
    # Tier 1: Check availability
    if not self.graph_created or not self._pgq_available:
        # Immediate fallback to SQL
        return super().find_shortest_path(start, end, language, max_depth)
    
    # Tier 2: Try graph optimization
    try:
        return self._find_shortest_path_graph(start, end, language, max_depth)
    except Exception as e:
        # On any failure, fallback to SQL
        self._log(f"Graph failed: {e}, using SQL fallback")
        return super().find_shortest_path(start, end, language, max_depth)
    
    # Result: ALWAYS works!
```

### Fallback Triggers

1. **PGQ not installed** → Use SQL immediately
2. **PGQ fails to load** → Use SQL immediately
3. **Graph not created** → Use SQL immediately
4. **Graph query fails** → Catch exception, use SQL
5. **Graph tables missing** → Use SQL

## SQL Implementations (ConceptNetTabular)

### Shortest Path - RECURSIVE CTE

```sql
WITH RECURSIVE paths(
    start_id, end_id, path_concepts, path_relations, 
    path_ids, path_length, end_reached
) AS (
    -- Base case: Direct edges
    SELECT ...
    FROM cn.edge e
    WHERE start_concept = 'cat'
    
    UNION ALL
    
    -- Recursive: Extend paths
    SELECT ...
    FROM paths
    JOIN cn.edge e ON paths.end_id = e.start_id
    WHERE NOT list_contains(paths.path_ids, e.end_id)  -- Prevent cycles
      AND paths.path_length < max_depth
)
SELECT path_concepts, path_relations, path_length
FROM paths
WHERE end_reached = true
ORDER BY path_length
LIMIT 1
```

### Related Concepts - JOIN with Weight

```sql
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
WHERE l_start.text = 'happy'
  AND r.name = 'synonym'
ORDER BY weight DESC
LIMIT 20
```

### Common Connections - 2-Hop JOIN

```sql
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
-- ... join concepts and labels ...
WHERE l1.text = 'cat' AND l2.text = 'dog'
LIMIT 10
```

### Centrality - GROUP BY Aggregation

```sql
SELECT 
    l.text as concept,
    lang.name as language,
    COUNT(*) as degree
FROM cn.concept c
JOIN cn.label l ON c.label_id = l.id
JOIN cn.language lang ON l.language_id = lang.id
JOIN cn.edge e ON (c.id = e.start_id OR c.id = e.end_id)
WHERE lang.name = 'en'
GROUP BY l.text, lang.name
ORDER BY degree DESC
LIMIT 20
```

## Graph Optimizations (ConceptNetGraph)

### When PGQ is Available

#### Shortest Path - Graph CTE
Uses pre-created `concept_vertices` and `concept_edges` tables:

```sql
WITH RECURSIVE paths(...) AS (
    SELECT ...
    FROM concept_edges e      -- Optimized table!
    JOIN concept_vertices v ON ...
    ...
)
```

Faster because:
- Pre-filtered language-specific data
- Optimized table structure
- Better query planning

#### Pattern Matching - GRAPH_TABLE

```sql
SELECT *
FROM GRAPH_TABLE(conceptnet_graph
    MATCH 
        (src:Concept WHERE src.concept_text = 'happy')
        -[e:relates_to WHERE e.relation_type = 'synonym']->
        (dst:Concept)
    COLUMNS (
        src.concept_text as from_concept,
        e.relation_type as relation,
        dst.concept_text as to_concept,
        e.weight as weight
    )
)
ORDER BY weight DESC
LIMIT 20
```

## Data Loading Strategies

### use_memory=True (In-Memory)

```python
# Load tables into memory
CREATE TABLE relation AS SELECT * FROM sqlite_scan('conceptnet.db', 'relation')
CREATE TABLE language AS SELECT * FROM sqlite_scan('conceptnet.db', 'language')
# ... etc for all tables

# Create cn. schema for compatibility
CREATE SCHEMA cn
CREATE VIEW cn.relation AS SELECT * FROM main.relation
# ... etc
```

**Result**: 
- ~34M edges loaded into RAM
- Both `table` and `cn.table` work
- Fastest query performance

### use_memory=False (Attached)

```python
# Attach SQLite database
ATTACH 'conceptnet.db' AS cn (TYPE sqlite)

# Create views without cn. prefix
CREATE VIEW relation AS SELECT * FROM cn.relation
CREATE VIEW language AS SELECT * FROM cn.language
# ... etc
```

**Result**:
- Tables stay on disk
- Both `cn.table` and `table` work
- Lower memory usage

## Design Benefits

### 1. Zero Code Duplication
- SQL implementation once in base class
- Graph class inherits automatically
- Override only what needs optimization

### 2. Bulletproof Reliability
- Graph fails → SQL takes over
- PGQ unavailable → SQL works
- Query error → SQL fallback
- **Never breaks!**

### 3. Easy to Extend

```python
# Add to base class
class ConceptNetTabular:
    def new_method(self, ...):
        # Implement in SQL
        return self._execute("SQL query...")

# Automatically available in graph!
graph = ConceptNetGraph()
graph.new_method()  # Works via inheritance

# Optionally optimize
class ConceptNetGraph(ConceptNetTabular):
    def new_method(self, ...):
        if not self.graph_created:
            return super().new_method(...)  # Fallback
        
        try:
            # Graph optimization
            return self._graph_optimized(...)
        except:
            return super().new_method(...)  # Fallback
```

### 4. Performance + Reliability

- When PGQ works: Best performance ⚡⚡⚡
- When PGQ fails: Still good via SQL 👍
- Always returns correct results ✅

## Testing Strategy

### 1. Test Base Class
- Verify SQL implementations
- Test all methods work
- Validate results

### 2. Test Inheritance
- Verify `ConceptNetGraph` IS-A `ConceptNetTabular`
- Test inherited methods work
- Test overridden methods work

### 3. Test Fallback
- Disable PGQ, verify SQL fallback
- Simulate failures, verify recovery
- Test both modes produce same results

### 4. Test Compatibility
- Run same code in both modes
- Verify plug-and-play replacement
- Check result consistency

## Performance Characteristics

| Metric | Tabular | Graph (PGQ) | Graph (Fallback) |
|--------|---------|-------------|------------------|
| Initialization | Fast | Slower (loads data) | Fast |
| Simple queries | Fast | Fast | Fast |
| Path finding | Good | Better | Good (same as Tabular) |
| Pattern match | Good | Best | Good (same as Tabular) |
| Aggregations | Good | Better | Good (same as Tabular) |
| Memory usage | Low | High (use_memory=True) | Low |

## Backwards Compatibility

- `ConceptNetDB` is an alias for `ConceptNetTabular`
- All imports continue to work
- All method signatures unchanged
- All return types unchanged
- Existing code runs without modification

## Future Enhancements

Easy to add with inheritance pattern:

```python
# In ConceptNetTabular:
def find_all_paths(self, start, end, max_paths=10):
    """SQL implementation with RECURSIVE CTE"""
    ...

# In ConceptNetGraph:
def find_all_paths(self, start, end, max_paths=10):
    """Graph optimization with fallback"""
    if not self.graph_created:
        return super().find_all_paths(start, end, max_paths)
    try:
        # Graph version
        ...
    except:
        return super().find_all_paths(start, end, max_paths)
```

Potential additions:
- `find_all_paths()` - Multiple paths between concepts
- `compute_pagerank()` - PageRank scores
- `find_communities()` - Community detection
- `find_bridges()` - Bridge edges

All would follow the same pattern:
1. SQL in base class
2. PGQ optimization in derived class
3. Automatic fallback

---

**Version**: 2.0.0 (Inheritance Architecture)  
**Design Pattern**: Template Method + Strategy  
**Key Innovation**: Automatic per-method SQL fallback

