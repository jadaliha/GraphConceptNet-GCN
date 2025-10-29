# ConceptNet Toolkit

A clean, unified Python interface for querying the ConceptNet knowledge graph using DuckDB with inheritance-based architecture and automatic SQL fallback.

## Features

- 🏗️ **Inheritance-Based Architecture**: `ConceptNetGraph` inherits from `ConceptNetTabular` for code reuse
- 🔄 **Automatic SQL Fallback**: Graph operations automatically fall back to SQL if PGQ fails
- 💾 **SQL Access Always Available**: Run raw SQL queries in both modes
- 🚀 **Two Modes**: Tabular (SQL-only, fast) and Graph (PGQ + fallback)
- 🎯 **Complete Method Parity**: All 13 methods available in both classes
- 🧪 **Well-Tested**: Comprehensive test suite ensuring compatibility

## Architecture

```
ConceptNetTabular (base class - pure SQL)
├── All methods implemented in SQL
├── RECURSIVE CTEs for path finding
├── Standard JOINs for queries
└── Works with any DuckDB installation

        ↓ inherits

ConceptNetGraph (derived class - PGQ + fallback)
├── Inherits ALL methods from ConceptNetTabular
├── Overrides 4 methods with PGQ optimizations
├── Automatic per-method fallback to SQL
└── Best performance + guaranteed reliability
```

**Key Innovation**: If a graph method fails, it automatically uses the SQL implementation from the parent class!

## Installation

```bash
cd conceptnet
pip install -e .
```

### Requirements

- Python 3.8+
- DuckDB 0.9.0+

## Quick Start

### Tabular Mode (SQL-based, always works)

```python
from conceptnet import conceptnet_tabular as conceptnet

# Load the database
conceptnet.load('en', db_path='path/to/conceptnet.db')

# All operations use pure SQL
synonyms = conceptnet.get_synonyms('happy')
print(f"Synonyms: {synonyms[:5]}")

# Find paths using RECURSIVE CTE
paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
if paths:
    print(f"Path: {' -> '.join(paths[0]['path'])}")

# Common connections via 2-hop JOIN
connections = conceptnet.find_common_connections('cat', 'dog', limit=5)
for conn in connections:
    print(f"{conn['word1']} --[{conn['relation1']}]--> "
          f"{conn['connecting_word']} --[{conn['relation2']}]--> {conn['word2']}")

# Execute raw SQL
results = conceptnet.execute("SELECT name FROM cn.relation LIMIT 10")
```

### Graph Mode (PGQ optimization + automatic SQL fallback)

```python
from conceptnet import conceptnet_graph as conceptnet

# Load with graph capabilities
conceptnet.load('en', db_path='path/to/conceptnet.db')

# Tries graph optimization, falls back to SQL on failure
paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
# If PGQ available: Uses optimized graph query
# If PGQ fails: Automatically uses RECURSIVE CTE
# Always returns results!

# Find connections (works even if graph fails)
connections = conceptnet.find_common_connections('cat', 'dog', limit=5)

# Analyze network (with fallback)
central = conceptnet.analyze_concept_centrality(language='en', limit=10)
for c in central[:5]:
    print(f"{c['concept']}: {c['degree']:,} connections")

# All basic methods inherited from parent
synonyms = conceptnet.get_synonyms('happy')

# SQL access always available
results = conceptnet.execute("SELECT COUNT(*) FROM concept_vertices")
```

## Complete API Reference

### Methods Available in Both Modes

All 13 methods work in both `conceptnet_tabular` and `conceptnet_graph`:

| Method | Tabular Implementation | Graph Implementation |
|--------|----------------------|---------------------|
| `get_all_relations()` | SQL query | Inherited |
| `get_all_languages()` | SQL query | Inherited |
| `get_synonyms(word)` | SQL JOIN | Inherited |
| `get_antonyms(word)` | SQL JOIN | Inherited |
| `get_related_words(word, relation)` | SQL JOIN | Inherited |
| `get_concepts_for_word(word)` | SQL query | Inherited |
| `get_edges_for_word(word)` | SQL JOIN | Inherited |
| `find_shortest_path(start, end)` | RECURSIVE CTE | Graph CTE → SQL |
| `find_related_concepts(word)` | SQL JOIN | GRAPH_TABLE → SQL |
| `find_common_connections(w1, w2)` | 2-hop JOIN | Graph pattern → SQL |
| `analyze_concept_centrality()` | GROUP BY | Graph tables → SQL |
| `get_statistics()` | SQL COUNT | Inherited |
| `execute(query)` | Direct SQL | Graph/SQL |

**→** indicates automatic fallback

### Common API

#### `load(language='en', db_path='conceptnet.db', **kwargs)`
Load the ConceptNet database.

**Args:**
- `language`: Language code (e.g., 'en', 'fr', 'de')
- `db_path`: Path to conceptnet.db file
- `verbose`: (optional) Print progress messages
- `use_memory`: (graph only) Load into memory for speed

#### `get_db()`
Get the database instance for direct access.

```python
db = conceptnet.get_db()
relations = db.get_all_relations()
stats = db.get_statistics()
```

#### `find_shortest_path(start_word, end_word, language=None, max_depth=6)`
Find shortest path between two concepts.

**Returns:** List of path dictionaries:
```python
[{
    'path': ['cat', 'animal', 'pet'],
    'relations': ['is_a', 'related_to'],
    'length': 2
}]
```

#### `find_related_concepts(word, relation_type=None, language=None, limit=20)`
Find concepts related to a word.

**Returns:** List of dictionaries:
```python
[{
    'from_concept': 'happy',
    'relation': 'synonym',
    'to_concept': 'joyful',
    'weight': 2.5
}]
```

#### `find_common_connections(word1, word2, language=None, limit=10)`
Find concepts connecting two words via 2-hop paths.

**Returns:** List of dictionaries:
```python
[{
    'word1': 'cat',
    'relation1': 'is_a',
    'connecting_word': 'animal',
    'relation2': 'is_a',
    'word2': 'dog'
}]
```

#### `analyze_concept_centrality(language=None, limit=20)`
Find most connected concepts.

**Returns:** List of dictionaries:
```python
[{
    'concept': 'person',
    'language': 'en',
    'degree': 15234
}]
```

#### `execute(query, params=None)`
Execute raw SQL query.

```python
# With cn. prefix (works in both modes)
results = conceptnet.execute("SELECT * FROM cn.relation WHERE name = ?", ('synonym',))

# Without prefix (graph mode with loaded tables)
results = conceptnet.execute("SELECT COUNT(*) FROM relation")
```

## Usage Examples

### Example 1: Word Relationships

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

word = 'happy'
print(f"Exploring '{word}':")
print(f"  Synonyms: {conceptnet.get_synonyms(word, limit=5)}")
print(f"  Antonyms: {conceptnet.get_antonyms(word, limit=5)}")

# Custom relation queries
related = conceptnet.get_related_words(word, 'related_to', limit=10)
print(f"  Related: {related}")
```

### Example 2: Semantic Paths

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en', verbose=False)

# Find connection paths
pairs = [('love', 'hate'), ('science', 'art'), ('cat', 'dog')]

for word1, word2 in pairs:
    paths = conceptnet.find_shortest_path(word1, word2, max_depth=5)
    if paths:
        path = paths[0]
        print(f"{word1} → {word2}: {path['length']} hops")
        print(f"  Path: {' → '.join(path['path'])}")
```

### Example 3: Network Analysis

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en')

# Most connected concepts
central = conceptnet.analyze_concept_centrality(language='en', limit=15)
print("Hub concepts:")
for i, c in enumerate(central, 1):
    print(f"{i:2d}. {c['concept']:20s} - {c['degree']:,} connections")

# What connects two concepts?
connections = conceptnet.find_common_connections('science', 'art', limit=10)
for conn in connections[:5]:
    print(f"  {conn['connecting_word']}: "
          f"{conn['word1']} [{conn['relation1']}] → "
          f"[{conn['relation2']}] {conn['word2']}")
```

### Example 4: Custom SQL Analysis

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

# Find most common relations
query = """
SELECT r.name, COUNT(*) as count
FROM cn.edge e
JOIN cn.relation r ON e.relation_id = r.id
GROUP BY r.name
ORDER BY count DESC
LIMIT 10
"""

results = conceptnet.execute(query)
print("Most common relations:")
for relation, count in results:
    print(f"  {relation:20s}: {count:,}")
```

## How Automatic Fallback Works

Each method in `ConceptNetGraph` tries graph optimization first, then falls back:

```python
def find_shortest_path(self, start, end, language='en', max_depth=6):
    # Check 1: Is PGQ available?
    if not self._pgq_available or not self.graph_created:
        return super().find_shortest_path(start, end, language, max_depth)
    
    # Try optimized graph version
    try:
        return self._find_shortest_path_graph(start, end, language, max_depth)
    except Exception:
        # Check 2: Did it fail? Use SQL!
        return super().find_shortest_path(start, end, language, max_depth)
```

**Result**: Always works, never breaks! 🛡️

## When to Use Which Mode

### Use Tabular Mode When:
- You only need basic queries (synonyms, antonyms, related words)
- You want guaranteed compatibility (no PGQ required)
- You want faster initialization
- Memory is limited
- **⚠️ Simple path finding only (max_depth ≤ 3)**

### Use Graph Mode When:
- You need shortest path finding (**especially depth > 3**)
- You want network analysis
- You want best performance (when PGQ is available)
- You want automatic fallback for reliability

**⚠️ IMPORTANT - Performance Warning**:

Tabular mode queries on SQLite database directly is **VERY SLOW** for complex operations like deep path finding. For queries like `find_shortest_path('iran', 'cat', max_depth=6)`, use **Graph Mode with `use_memory=True`** instead:

```python
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)  # 15-20 second one-time load
# Now path finding is 100x faster!
paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=4)
```

See **[PERFORMANCE.md](PERFORMANCE.md)** for detailed optimization guide.

**Note**: Both modes have identical APIs, so switching is just one line!

## Testing

Run the test suite:

```bash
# Install dev dependencies
pip install -e .[dev]

# Run all tests
pytest conceptnet/tests/ -v

# Test inheritance and fallback
pytest conceptnet/tests/test_compatibility.py -v

# Run specific tests
pytest conceptnet/tests/test_tabular.py -v
pytest conceptnet/tests/test_graph.py -v
```

## Performance Characteristics

| Operation | Tabular (SQL) | Graph (PGQ) | Graph (Fallback) |
|-----------|---------------|-------------|------------------|
| Simple queries | Fast ⚡ | Fast ⚡ | Fast ⚡ |
| Shortest path | Good 👍 | Better ⚡⚡ | Good 👍 |
| Pattern match | Good 👍 | Best ⚡⚡⚡ | Good 👍 |
| Centrality | Good 👍 | Better ⚡⚡ | Good 👍 |

**Memory modes** (graph only):
- `use_memory=True`: Loads ~10GB into RAM, fastest queries
- `use_memory=False`: Uses disk, slower but memory-efficient

## Troubleshooting

### "Database file not found"
Provide the correct path to `conceptnet.db`:
```python
conceptnet.load('en', db_path='/full/path/to/conceptnet.db')
```

### Graph mode falls back to SQL
This is normal and expected! DuckPGQ is not always available:
```
⚠️  PGQ extension not available, using SQL fallback
```
Your code continues working with SQL implementations.

### Import errors
Install the package:
```bash
cd conceptnet
pip install -e .
```

## Architecture Highlights

### Inheritance Hierarchy
- `ConceptNetTabular`: Base class with all methods in SQL
- `ConceptNetGraph`: Inherits from `ConceptNetTabular`, adds PGQ optimizations
- Automatic fallback: Graph → SQL on any failure

### Design Benefits
1. **Zero Code Duplication**: SQL once, inherit everywhere
2. **Bulletproof Reliability**: Always falls back to working SQL
3. **Easy to Extend**: Add method to base, automatically in both
4. **Performance**: Best of both worlds when PGQ works

## Contributing

To add a new method:

1. Implement in `ConceptNetTabular` using SQL
2. Optionally override in `ConceptNetGraph` with PGQ
3. Add fallback: `return super().method_name(...)`
4. Tests automatically verify both work!

## License

MIT License

## Acknowledgments

- ConceptNet project for the knowledge graph
- DuckDB team for the amazing database engine
- DuckPGQ for graph query capabilities

---

**Version**: 2.0.0 (Inheritance Architecture)  
**Documentation**: See `QUICKSTART.md`, `EXAMPLES.md`, `INSTALLATION.md`  
**Architecture Details**: See `ARCHITECTURE.md`
