# ConceptNet Toolkit - Quick Start

Get up and running in 5 minutes!

## Installation

```bash
cd conceptnet
pip install -e .
```

**Requirements**: Python 3.8+, DuckDB 0.9.0+

## Choose Your Mode

The toolkit has two modes with **identical APIs**:

- **Tabular Mode**: Pure SQL, always works, fast initialization
- **Graph Mode**: PGQ optimizations + automatic SQL fallback

## Quick Start - Tabular Mode

```python
from conceptnet import conceptnet_tabular as conceptnet

# Load database (adjust path)
conceptnet.load('en', db_path='../conceptnet_graph/conceptnet.db')

# Basic queries
synonyms = conceptnet.get_synonyms('happy')
print(f"Synonyms: {synonyms[:5]}")

antonyms = conceptnet.get_antonyms('hot')
print(f"Antonyms: {antonyms[:5]}")

# Find paths (uses RECURSIVE CTE)
paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
if paths:
    print(f"Path: {' → '.join(paths[0]['path'])}")

# Find connections
connections = conceptnet.find_common_connections('cat', 'dog', limit=3)
for conn in connections:
    print(f"{conn['word1']} → {conn['connecting_word']} → {conn['word2']}")
```

## Quick Start - Graph Mode

```python
from conceptnet import conceptnet_graph as conceptnet

# Load with graph capabilities
conceptnet.load('en', db_path='../conceptnet_graph/conceptnet.db')

# Same API as tabular mode!
synonyms = conceptnet.get_synonyms('happy')

# Find paths (tries PGQ, falls back to SQL)
paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
if paths:
    print(f"Path: {' → '.join(paths[0]['path'])}")

# Graph-specific: analyze network
central = conceptnet.analyze_concept_centrality(language='en', limit=10)
for c in central[:5]:
    print(f"{c['concept']}: {c['degree']:,} connections")

# Find related concepts
related = conceptnet.find_related_concepts('happy', relation_type='synonym')
for rel in related[:5]:
    print(f"{rel['to_concept']} (weight: {rel['weight']:.2f})")
```

## Key Difference

**Both modes have the same API!** The difference:

- **Tabular**: All operations use SQL (RECURSIVE CTEs, JOINs)
- **Graph**: Tries PGQ optimizations, automatically falls back to SQL

**Result**: Graph mode is faster when PGQ works, but tabular is guaranteed!

## Common Patterns

### Pattern 1: Exploring Word Relationships

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

word = 'cat'
print(f"Exploring '{word}':")
print(f"  Synonyms: {conceptnet.get_synonyms(word, limit=5)}")
print(f"  Is-a: {conceptnet.get_related_words(word, 'is_a', limit=5)}")
print(f"  Part-of: {conceptnet.get_related_words(word, 'part_of', limit=5)}")
```

### Pattern 2: Finding Semantic Paths

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en', verbose=False)

pairs = [('love', 'hate'), ('science', 'art')]
for word1, word2 in pairs:
    paths = conceptnet.find_shortest_path(word1, word2, max_depth=5)
    if paths:
        print(f"{word1} → {word2}: {paths[0]['length']} hops")
```

### Pattern 3: Network Analysis

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en')

# Most connected concepts
central = conceptnet.analyze_concept_centrality(language='en', limit=15)
for i, c in enumerate(central, 1):
    print(f"{i}. {c['concept']}: {c['degree']:,} connections")
```

### Pattern 4: Custom SQL

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

# Most common relations
query = """
SELECT r.name, COUNT(*) as count
FROM cn.edge e
JOIN cn.relation r ON e.relation_id = r.id
GROUP BY r.name
ORDER BY count DESC
LIMIT 10
"""

results = conceptnet.execute(query)
for relation, count in results:
    print(f"{relation}: {count:,}")
```

## Switching Between Modes

Just change one line!

```python
# from conceptnet import conceptnet_tabular as conceptnet
from conceptnet import conceptnet_graph as conceptnet  # ← Change this

# Rest of code stays the same:
conceptnet.load('en')
synonyms = conceptnet.get_synonyms('happy')
paths = conceptnet.find_shortest_path('cat', 'pet')
```

## Direct Class Usage

```python
from conceptnet.core import ConceptNetTabular, ConceptNetGraph

# Tabular: guaranteed SQL
db = ConceptNetTabular('conceptnet.db')
path = db.find_shortest_path('cat', 'pet')

# Graph: PGQ + fallback
graph = ConceptNetGraph('conceptnet.db', use_memory=True)
graph.connect()
graph.load_data()
graph.create_property_graph('en')
path = graph.find_shortest_path('cat', 'pet')  # Auto-fallback!
```

## Running Tests

```bash
# Install dev dependencies
pip install -e .[dev]

# Run tests
pytest conceptnet/tests/ -v
```

## Next Steps

1. ✅ **You're ready!** Start using the examples above
2. 📖 Read [README.md](README.md) for complete API reference
3. 🏗️ See [ARCHITECTURE.md](ARCHITECTURE.md) for design details
4. 💡 Check [EXAMPLES.md](EXAMPLES.md) for more use cases
5. 🔧 See [INSTALLATION.md](INSTALLATION.md) for troubleshooting

## Tips

- **Start with tabular mode** - simpler, always works
- **Try graph mode** - faster when PGQ is available
- **Use SQL directly** - both modes support `execute()`
- **Switch easily** - identical API between modes

## Quick Reference

| Need | Use |
|------|-----|
| Synonyms/antonyms | `get_synonyms()`, `get_antonyms()` |
| Related words | `get_related_words(word, relation)` |
| Shortest path | `find_shortest_path(start, end)` |
| Common links | `find_common_connections(w1, w2)` |
| Network hubs | `analyze_concept_centrality()` |
| Custom query | `execute(sql_query)` |

**Happy coding!** 🚀
