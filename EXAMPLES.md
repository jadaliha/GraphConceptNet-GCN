# ConceptNet Toolkit - Usage Examples

Practical examples for common use cases.

## Table of Contents

1. [Basic Queries](#basic-queries)
2. [Finding Relationships](#finding-relationships)
3. [Graph Analysis](#graph-analysis)
4. [Custom SQL Queries](#custom-sql-queries)
5. [Switching Between Modes](#switching-between-modes)

## Basic Queries

### Example 1: Get all available relations

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en', db_path='../conceptnet_graph/conceptnet.db')

# Get database instance
db = conceptnet.get_db()

# List all relation types
relations = db.get_all_relations()
print(f"Total relations: {len(relations)}")
print(f"Sample relations: {relations[:10]}")

# Common relations you'll use
common_relations = [
    'synonym',
    'antonym', 
    'is_a',           # hypernym (cat is_a animal)
    'part_of',
    'related_to',
    'used_for',
    'capable_of',
    'has_property',
]

for rel in common_relations:
    if rel in relations:
        print(f"  ✓ {rel}")
```

### Example 2: Explore word meanings

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')
db = conceptnet.get_db()

word = 'bank'

# Get all concepts for this word (different senses)
concepts = db.get_concepts_for_word(word, limit=10)
print(f"\nConcepts for '{word}':")
for c in concepts:
    sense = f" ({c['sense']})" if c['sense'] else ""
    print(f"  ID {c['id']}: {c['text']}{sense}")

# Get all relationships
edges = db.get_edges_for_word(word, limit=20)
print(f"\nRelationships (showing {len(edges)}):")
for edge in edges[:10]:
    if edge['start'] == word:
        print(f"  {edge['start']} --[{edge['relation']}]--> {edge['end']}")
    else:
        print(f"  {edge['start']} <--[{edge['relation']}]-- {edge['end']}")
```

### Example 3: Thesaurus-like functionality

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

word = 'happy'

print(f"Thesaurus for '{word}':")
print("\n[SYNONYMS]")
synonyms = conceptnet.get_synonyms(word, limit=10)
for syn in synonyms:
    print(f"  • {syn}")

print("\n[ANTONYMS]")
antonyms = conceptnet.get_antonyms(word, limit=10)
for ant in antonyms:
    print(f"  • {ant}")

print("\n[RELATED]")
related = conceptnet.get_related_words(word, 'related_to', limit=10)
for rel in related:
    print(f"  • {rel}")
```

## Finding Relationships

### Example 4: What is X?

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')
db = conceptnet.get_db()

words_to_define = ['cat', 'democracy', 'computer', 'happiness']

for word in words_to_define:
    print(f"\nWhat is a {word}?")
    
    # Hypernyms tell us what category something belongs to
    hypernyms = db.get_hypernyms(word, limit=5)
    for h in hypernyms:
        print(f"  • {word} is a {h}")
    
    # Used for tells us its purpose
    used_for = conceptnet.get_related_words(word, 'used_for', limit=3)
    if used_for:
        print(f"  Used for: {', '.join(used_for)}")
    
    # Properties
    properties = conceptnet.get_related_words(word, 'has_property', limit=3)
    if properties:
        print(f"  Properties: {', '.join(properties)}")
```

### Example 5: Find connections between concepts

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

pairs = [
    ('cat', 'dog'),
    ('love', 'hate'),
    ('science', 'art'),
    ('coffee', 'tea'),
]

print("Common connections between concepts:\n")

for word1, word2 in pairs:
    print(f"\n{word1.upper()} ↔ {word2.upper()}")
    connections = conceptnet.find_common_connections(word1, word2, limit=5)
    
    if connections:
        for i, conn in enumerate(connections, 1):
            print(f"  {i}. {conn['word1']} --[{conn['relation1']}]--> "
                  f"{conn['connecting_word']} --[{conn['relation2']}]--> {conn['word2']}")
    else:
        print("  (no direct 2-hop connections found)")
```

## Graph Analysis

### Example 6: Shortest paths between concepts

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en', verbose=False)

concept_pairs = [
    ('cat', 'pet'),
    ('happy', 'joy'),
    ('computer', 'technology'),
    ('water', 'ocean'),
]

print("Shortest paths in ConceptNet:\n")

for start, end in concept_pairs:
    print(f"\n{start.upper()} → {end.upper()}")
    
    paths = conceptnet.find_shortest_path(start, end, max_depth=5)
    
    if paths:
        path_info = paths[0]
        print(f"  Length: {path_info['length']} hops")
        print(f"  Path:")
        
        for i, concept in enumerate(path_info['path']):
            print(f"    {concept}")
            if i < len(path_info['relations']):
                print(f"      |--[{path_info['relations'][i]}]-->")
    else:
        print("  (no path found within depth limit)")
```

### Example 7: Network centrality analysis

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en', verbose=False)

print("Most Central Concepts in ConceptNet (English)\n")
print("These are the 'hub' concepts with most connections:\n")

central = conceptnet.analyze_concept_centrality(limit=20)

for i, concept_info in enumerate(central, 1):
    concept = concept_info['concept']
    degree = concept_info['degree']
    print(f"{i:2d}. {concept:25s} - {degree:6,} connections")

# Analyze specific concepts
print("\n\nCentrality of specific concepts:")
test_words = ['love', 'water', 'computer', 'think', 'good']

for word in test_words:
    # Find this word in the centrality results
    # In a real application, you'd query this directly
    db = conceptnet.get_db()
    edges = db.get_edges_for_word(word, limit=1000)
    print(f"  {word:15s}: ~{len(edges):4d} edges")
```

### Example 8: Exploring semantic neighborhoods

```python
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en', verbose=False)

central_concept = 'happiness'

print(f"Semantic neighborhood of '{central_concept}':\n")

# Get related concepts grouped by relation
related = conceptnet.find_related_concepts(central_concept, limit=50)

# Group by relation type
from collections import defaultdict
by_relation = defaultdict(list)

for rel in related:
    by_relation[rel['relation']].append(
        (rel['to_concept'], rel['weight'])
    )

# Display top relationships
for relation, concepts in sorted(by_relation.items()):
    # Sort by weight
    concepts.sort(key=lambda x: x[1], reverse=True)
    top_concepts = [c[0] for c in concepts[:5]]
    
    print(f"\n[{relation}]")
    for concept in top_concepts:
        print(f"  • {concept}")
```

## Custom SQL Queries

### Example 9: Statistical analysis

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

# Query 1: Most common relations
print("Most common relation types:\n")
query1 = """
SELECT r.name, COUNT(*) as count
FROM cn.edge e
JOIN cn.relation r ON e.relation_id = r.id
GROUP BY r.name
ORDER BY count DESC
LIMIT 15
"""
results = conceptnet.execute(query1)
for relation, count in results:
    print(f"  {relation:20s}: {count:>8,}")

# Query 2: Language distribution
print("\n\nTop languages by concept count:\n")
query2 = """
SELECT lang.name, COUNT(DISTINCT c.id) as concept_count
FROM cn.concept c
JOIN cn.label l ON c.label_id = l.id
JOIN cn.language lang ON l.language_id = lang.id
GROUP BY lang.name
ORDER BY concept_count DESC
LIMIT 10
"""
results = conceptnet.execute(query2)
for language, count in results:
    print(f"  {language:5s}: {count:>8,} concepts")
```

### Example 10: Finding patterns

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

# Find all concepts that are "capable_of" thinking
query = """
SELECT DISTINCT l_start.text as concept
FROM cn.edge e
JOIN cn.relation r ON e.relation_id = r.id
JOIN cn.concept c_start ON e.start_id = c_start.id
JOIN cn.concept c_end ON e.end_id = c_end.id
JOIN cn.label l_start ON c_start.label_id = l_start.id
JOIN cn.label l_end ON c_end.label_id = l_end.id
JOIN cn.language lang_start ON l_start.language_id = lang_start.id
WHERE r.name = 'capable_of'
  AND l_end.text = 'think'
  AND lang_start.name = 'en'
LIMIT 20
"""

results = conceptnet.execute(query)
print("Things that can think:")
for (concept,) in results:
    print(f"  • {concept}")
```

### Example 11: Complex pattern matching

```python
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')

# Find things that are both "used_for eating" and "made_of plants"
query = """
SELECT DISTINCT l.text
FROM cn.concept c
JOIN cn.label l ON c.label_id = l.id
JOIN cn.language lang ON l.language_id = lang.id
JOIN cn.edge e1 ON c.id = e1.start_id
JOIN cn.edge e2 ON c.id = e2.start_id
JOIN cn.relation r1 ON e1.relation_id = r1.id
JOIN cn.relation r2 ON e2.relation_id = r2.id
JOIN cn.concept c1 ON e1.end_id = c1.id
JOIN cn.concept c2 ON e2.end_id = c2.id
JOIN cn.label l1 ON c1.label_id = l1.id
JOIN cn.label l2 ON c2.label_id = l2.id
WHERE lang.name = 'en'
  AND r1.name = 'used_for'
  AND l1.text = 'eating'
  AND r2.name = 'made_of'
  AND l2.text LIKE '%plant%'
LIMIT 10
"""

results = conceptnet.execute(query)
print("Things used for eating and made from plants:")
for (item,) in results:
    print(f"  • {item}")
```

## Switching Between Modes

### Example 12: Same code, different modes

```python
# This code works with BOTH modes!

# Try with tabular:
# from conceptnet import conceptnet_tabular as conceptnet

# Or with graph:
from conceptnet import conceptnet_graph as conceptnet

conceptnet.load('en')

# These operations work in both modes:
synonyms = conceptnet.get_synonyms('happy', limit=5)
print(f"Synonyms: {synonyms}")

antonyms = conceptnet.get_antonyms('hot', limit=5)
print(f"Antonyms: {antonyms}")

connections = conceptnet.find_common_connections('cat', 'dog', limit=3)
print(f"Connections: {len(connections)}")

# SQL works in both:
results = conceptnet.execute("SELECT name FROM cn.relation LIMIT 5")
print(f"Relations: {[r[0] for r in results]}")

# Graph-specific (only works in graph mode):
if hasattr(conceptnet, 'find_shortest_path'):
    paths = conceptnet.find_shortest_path('cat', 'pet', max_depth=4)
    if paths:
        print(f"Path length: {paths[0]['length']}")
```

### Example 13: Fallback pattern

```python
def get_connection_analysis(word1, word2, use_graph=True):
    """
    Analyze connections with automatic fallback.
    Tries graph mode first, falls back to tabular if needed.
    """
    if use_graph:
        try:
            from conceptnet import conceptnet_graph as conceptnet
            conceptnet.load('en', verbose=False)
            
            # Try graph-specific features
            paths = conceptnet.find_shortest_path(word1, word2, max_depth=5)
            connections = conceptnet.find_common_connections(word1, word2, limit=10)
            
            return {
                'mode': 'graph',
                'shortest_path': paths[0] if paths else None,
                'connections': connections
            }
        except Exception as e:
            print(f"Graph mode failed ({e}), falling back to tabular...")
            use_graph = False
    
    if not use_graph:
        from conceptnet import conceptnet_tabular as conceptnet
        conceptnet.load('en')
        
        connections = conceptnet.find_common_connections(word1, word2, limit=10)
        
        return {
            'mode': 'tabular',
            'shortest_path': None,
            'connections': connections
        }

# Usage
result = get_connection_analysis('science', 'art', use_graph=True)
print(f"Analysis mode: {result['mode']}")
print(f"Found {len(result['connections'])} connections")
if result['shortest_path']:
    print(f"Shortest path: {result['shortest_path']['length']} hops")
```

## Performance Tips

```python
# Tip 1: Reuse database instance
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en')
db = conceptnet.get_db()

# Good: Reuse db instance for multiple queries
for word in ['cat', 'dog', 'bird']:
    synonyms = db.get_synonyms(word)
    print(f"{word}: {len(synonyms)} synonyms")

# Tip 2: Use LIMIT to control result size
connections = conceptnet.find_common_connections('a', 'the', limit=10)  # Fast
# vs
# connections = conceptnet.find_common_connections('a', 'the', limit=10000)  # Slower

# Tip 3: For graph mode, use memory mode for better performance
from conceptnet import conceptnet_graph as conceptnet
conceptnet.load('en', use_memory=True)  # Faster queries, more RAM
# vs
# conceptnet.load('en', use_memory=False)  # Slower queries, less RAM
```

