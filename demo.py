#!/usr/bin/env python3
"""
Demo script showing both tabular and graph modes of ConceptNet toolkit.

Run this script to see the package in action!
"""

import sys
from pathlib import Path


def demo_tabular_mode():
    """Demonstrate tabular mode."""
    print("="*80)
    print("TABULAR MODE DEMO")
    print("="*80)
    
    from conceptnet import conceptnet_tabular as conceptnet
    
    # Adjust path to your conceptnet.db location
    db_path = Path(__file__).parent.parent / "conceptnet_graph" / "conceptnet.db"
    
    if not db_path.exists():
        print(f"\n❌ Database not found at: {db_path}")
        print("Please update the db_path in demo.py to point to your conceptnet.db file")
        return False
    
    print(f"\nLoading ConceptNet from: {db_path}")
    conceptnet.load('en', db_path=str(db_path))
    
    # Demo 1: Database info
    print("\n" + "-"*80)
    print("1. Database Information")
    print("-"*80)
    db = conceptnet.get_db()
    stats = db.get_statistics()
    for table, count in stats.items():
        print(f"  {table:15s}: {count:>12,} rows")
    
    # Demo 2: Relations
    print("\n" + "-"*80)
    print("2. Available Relations")
    print("-"*80)
    relations = db.get_all_relations()
    print(f"  Total: {len(relations)} relation types")
    print(f"  Sample: {', '.join(relations[:10])}")
    
    # Demo 3: Synonyms
    print("\n" + "-"*80)
    print("3. Find Synonyms")
    print("-"*80)
    word = 'happy'
    synonyms = conceptnet.get_synonyms(word, limit=10)
    print(f"  Synonyms of '{word}': {', '.join(synonyms[:5])}")
    
    # Demo 4: Antonyms
    print("\n" + "-"*80)
    print("4. Find Antonyms")
    print("-"*80)
    word = 'hot'
    antonyms = conceptnet.get_antonyms(word, limit=10)
    print(f"  Antonyms of '{word}': {', '.join(antonyms[:5])}")
    
    # Demo 5: Common connections
    print("\n" + "-"*80)
    print("5. Find Common Connections")
    print("-"*80)
    word1, word2 = 'cat', 'dog'
    connections = conceptnet.find_common_connections(word1, word2, limit=5)
    print(f"  Connections between '{word1}' and '{word2}':")
    for conn in connections[:3]:
        print(f"    {conn['word1']} --[{conn['relation1']}]--> "
              f"{conn['connecting_word']} --[{conn['relation2']}]--> {conn['word2']}")
    
    # Demo 6: SQL query
    print("\n" + "-"*80)
    print("6. Custom SQL Query")
    print("-"*80)
    query = "SELECT name FROM cn.relation ORDER BY name LIMIT 5"
    results = conceptnet.execute(query)
    print(f"  First 5 relations (via SQL): {[r[0] for r in results]}")
    
    print("\n✓ Tabular mode demo completed!")
    return True


def demo_graph_mode():
    """Demonstrate graph mode."""
    print("\n\n")
    print("="*80)
    print("GRAPH MODE DEMO")
    print("="*80)
    
    from conceptnet import conceptnet_graph as conceptnet
    
    db_path = Path(__file__).parent.parent / "conceptnet_graph" / "conceptnet.db"
    
    if not db_path.exists():
        print(f"\n❌ Database not found at: {db_path}")
        return False
    
    print(f"\nLoading ConceptNet with graph capabilities...")
    print("(This may take a minute to load data into memory)")
    conceptnet.load('en', db_path=str(db_path), verbose=True)
    
    # Demo 1: Shortest path
    print("\n" + "-"*80)
    print("1. Shortest Path Finding")
    print("-"*80)
    start, end = 'cat', 'pet'
    print(f"  Finding path: '{start}' → '{end}'")
    paths = conceptnet.find_shortest_path(start, end, max_depth=4)
    if paths:
        path = paths[0]
        print(f"  ✓ Found path with {path['length']} hops:")
        for i, concept in enumerate(path['path']):
            print(f"    {concept}")
            if i < len(path['relations']):
                print(f"      |--[{path['relations'][i]}]-->")
    
    # Demo 2: Related concepts
    print("\n" + "-"*80)
    print("2. Find Related Concepts")
    print("-"*80)
    word = 'happy'
    related = conceptnet.find_related_concepts(word, relation_type='synonym', limit=5)
    print(f"  Synonyms of '{word}' (via graph pattern):")
    for rel in related:
        print(f"    • {rel['to_concept']} (weight: {rel['weight']:.2f})")
    
    # Demo 3: Common connections (same API as tabular)
    print("\n" + "-"*80)
    print("3. Common Connections (same as tabular API)")
    print("-"*80)
    word1, word2 = 'science', 'art'
    connections = conceptnet.find_common_connections(word1, word2, limit=3)
    print(f"  Connections between '{word1}' and '{word2}':")
    for conn in connections:
        print(f"    {conn['word1']} --[{conn['relation1']}]--> "
              f"{conn['connecting_word']} --[{conn['relation2']}]--> {conn['word2']}")
    
    # Demo 4: Centrality analysis
    print("\n" + "-"*80)
    print("4. Centrality Analysis")
    print("-"*80)
    central = conceptnet.analyze_concept_centrality(limit=10)
    print(f"  Most connected concepts:")
    for i, c in enumerate(central[:5], 1):
        print(f"    {i}. {c['concept']:20s} - {c['degree']:>6,} connections")
    
    # Demo 5: SQL access (works in graph mode too!)
    print("\n" + "-"*80)
    print("5. SQL Access (same as tabular)")
    print("-"*80)
    db = conceptnet.get_db()
    synonyms = db.get_synonyms('happy', limit=5)
    print(f"  Synonyms of 'happy': {synonyms}")
    
    print("\n✓ Graph mode demo completed!")
    
    # Cleanup
    conceptnet.close()
    return True


def main():
    """Run all demos."""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "ConceptNet Toolkit Demo" + " "*35 + "║")
    print("╚" + "="*78 + "╝")
    
    print("\nThis demo shows both modes of operation:")
    print("  1. Tabular mode - Fast SQL queries")
    print("  2. Graph mode   - Full graph capabilities")
    print()
    
    # Run demos
    success = True
    
    try:
        if not demo_tabular_mode():
            success = False
    except Exception as e:
        print(f"\n❌ Tabular mode demo failed: {e}")
        import traceback
        traceback.print_exc()
        success = False
    
    try:
        if success and not demo_graph_mode():
            success = False
    except Exception as e:
        print(f"\n❌ Graph mode demo failed: {e}")
        import traceback
        traceback.print_exc()
        success = False
    
    # Summary
    print("\n\n")
    print("="*80)
    print("DEMO COMPLETE")
    print("="*80)
    
    if success:
        print("\n✓ All demos ran successfully!")
        print("\nNext steps:")
        print("  - Read README.md for full documentation")
        print("  - Check QUICKSTART.md for getting started")
        print("  - Explore EXAMPLES.md for more use cases")
        print("  - Run tests: pytest conceptnet/tests/ -v")
    else:
        print("\n⚠️  Some demos failed. Check error messages above.")
        print("\nMake sure:")
        print("  1. conceptnet.db exists and path is correct")
        print("  2. DuckDB is installed: pip install duckdb")
        print("  3. Package is installed: pip install -e .")
    
    print()


if __name__ == '__main__':
    main()

