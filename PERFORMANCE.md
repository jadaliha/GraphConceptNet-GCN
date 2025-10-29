# ConceptNet Toolkit - Performance Guide

## Performance Characteristics

The ConceptNet database is **very large** (~34M edges, ~28M concepts), so query performance depends heavily on how you access it.

## Quick Performance Tips

### ❌ SLOW: Tabular Mode with Direct SQLite Access
```python
from conceptnet import conceptnet_tabular as conceptnet
conceptnet.load('en')  # Uses sqlite_scan - SLOW for complex queries!
paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=6)  # Can timeout!
```

**Why slow?** DuckDB scans the SQLite file for every query. Complex recursive queries explore millions of edges through this slow interface.

### ✅ FAST: Graph Mode with In-Memory Loading
```python
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)  # Load ~10GB into RAM - ONE TIME COST
paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=4)  # Much faster!
```

**Why fast?** Data loaded into memory once, then all queries are in-memory operations.

## Performance Comparison

| Operation | Tabular (SQLite) | Graph (Memory) | Speedup |
|-----------|------------------|----------------|---------|
| Load time | Instant | ~15-20 seconds | N/A |
| Simple queries | Fast (< 1s) | Fast (< 0.1s) | 10x |
| Shortest path (depth 3) | Slow (10-60s) | Fast (1-5s) | 10-50x |
| Shortest path (depth 6) | **VERY SLOW** (timeout!) | Moderate (10-30s) | 100x+ |
| Network analysis | VERY SLOW | Fast (1-10s) | 100x+ |

## Optimizing Shortest Path Queries

### Strategy 1: Reduce max_depth

```python
# BAD: Deep search on large graph
paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=6)  # Explores millions of paths!

# GOOD: Shallow search
paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=3)  # Much faster!
```

**Rule of thumb**: Each additional depth level increases search space exponentially.

### Strategy 2: Use Graph Mode with Memory

```python
# One-time setup (15-20 seconds)
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)

# Then all queries are fast
paths1 = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)     # Fast
paths2 = conceptnet.find_shortest_path('love', 'hate', max_depth=4)   # Fast
paths3 = conceptnet.find_shortest_path('science', 'art', max_depth=4) # Fast
```

### Strategy 3: Check Concept Exists First

```python
# Check if path is feasible
concepts_iran = conceptnet.get_concepts_for_word('iran', 'en')
concepts_cat = conceptnet.get_concepts_for_word('cat', 'en')

if not concepts_iran or not concepts_cat:
    print("One or both concepts don't exist!")
else:
    paths = conceptnet.find_shortest_path('iran', 'cat', max_depth=3)
```

## When to Use Each Mode

### Use Tabular Mode When:
- ✅ Simple queries (synonyms, antonyms, related words)
- ✅ Short paths (max_depth ≤ 3)
- ✅ Limited memory
- ✅ One-off queries
- ❌ **NOT** for deep path finding
- ❌ **NOT** for network analysis

### Use Graph Mode When:
- ✅ Path finding (any depth)
- ✅ Network analysis (centrality, patterns)
- ✅ Multiple complex queries
- ✅ Have 10-15GB RAM available
- ✅ Best performance needed

## Memory Usage

| Mode | RAM Usage | Load Time | Query Speed |
|------|-----------|-----------|-------------|
| Tabular (SQLite) | < 100MB | Instant | Slow for complex queries |
| Graph (Memory) | ~10-12GB | 15-20s | Fast for all queries |

## Troubleshooting Slow Queries

### Problem: `find_shortest_path` times out

**Symptoms**: Query runs forever, no results

**Causes**:
1. Using tabular mode with deep search (max_depth > 4)
2. Searching between very distant/unrelated concepts
3. One concept has many connections (explores too many paths)

**Solutions**:
```python
# Solution 1: Reduce max_depth
paths = conceptnet.find_shortest_path('a', 'b', max_depth=3)  # Instead of 6

# Solution 2: Use graph mode with memory
conceptnet.load('en', use_memory=True)

# Solution 3: Add timeout wrapper
import signal

def timeout_handler(signum, frame):
    raise TimeoutError("Query timeout")

signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(10)  # 10 second timeout
try:
    paths = conceptnet.find_shortest_path('a', 'b', max_depth=4)
except TimeoutError:
    print("Query too slow, try reducing max_depth")
finally:
    signal.alarm(0)
```

### Problem: Graph mode uses too much memory

**Solution**: Use disk-based mode
```python
# Uses disk instead of memory
conceptnet.load('en', use_memory=False)

# Still faster than tabular for complex queries
# Slower than use_memory=True but doesn't use 10GB RAM
```

## Query Optimization Tips

### 1. Filter Relations

The recursive query has been optimized to only use semantic relations:
- `related_to`, `synonym`, `is_a`
- `at_location`, `part_of`, `has_a`

This reduces the search space significantly. To customize:

```python
# Edit core/tabular.py, line ~330
# Change the relation filter:
AND r.name IN ('related_to', 'synonym', 'is_a')  # Your desired relations
```

### 2. Bidirectional Search (Advanced)

For very distant concepts, consider implementing bidirectional BFS:
- Search from both start and end simultaneously
- Meet in the middle
- Can be 100x faster for long paths

### 3. Limit Result Count

```python
# Get just one path (default)
paths = conceptnet.find_shortest_path('a', 'b')  # LIMIT 1

# If you modified to get multiple, use small limits
# paths = conceptnet.find_all_paths('a', 'b', limit=5)  # Not 100!
```

## Real-World Examples

### Example 1: Fast Queries

```python
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)  # One-time cost

# All these are fast:
conceptnet.get_synonyms('happy')                      # < 0.1s
conceptnet.get_related_words('cat', 'is_a')          # < 0.1s  
conceptnet.find_shortest_path('cat', 'pet', max_depth=3)  # 1-2s
conceptnet.analyze_concept_centrality(limit=20)      # 2-5s
```

### Example 2: Slow Queries (Avoid)

```python
from conceptnet import conceptnet_tabular as conceptnet
conceptnet.load('en')  # SQLite mode

# These will be VERY SLOW:
conceptnet.find_shortest_path('iran', 'cat', max_depth=6)     # TIMEOUT!
conceptnet.find_shortest_path('random1', 'random2', max_depth=5)  # TIMEOUT!
conceptnet.analyze_concept_centrality(limit=100)              # Very slow
```

## Recommended Workflow

```python
# 1. Start with tabular for exploration
from conceptnet import conceptnet_tabular as conceptnet
conceptnet.load('en')

# 2. Try simple queries
synonyms = conceptnet.get_synonyms('happy')
related = conceptnet.get_related_words('cat', 'is_a')

# 3. For complex queries, switch to graph mode
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)  # One-time 20s wait

# 4. Now everything is fast!
paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
central = conceptnet.analyze_concept_centrality()
```

## Summary

✅ **DO**:
- Use graph mode with `use_memory=True` for complex queries
- Keep `max_depth` ≤ 4 for reasonable performance
- Filter to semantic relations only
- Check concepts exist before path finding

❌ **DON'T**:
- Use tabular mode for path finding with depth > 3
- Search between very distant/unrelated concepts with high depth
- Set `max_depth` > 6 (exponential explosion)
- Run complex queries on SQLite-attached data

---

**Performance Rule**: If your query takes > 5 seconds, switch to graph mode with `use_memory=True`!

