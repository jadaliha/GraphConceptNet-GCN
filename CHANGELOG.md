# Changelog

All notable changes to the ConceptNet Toolkit.

## [2.0.0] - 2025-10-29

### Major Architecture Refactoring

**Breaking Changes**: None (fully backwards compatible)

### Added
- **Inheritance-based architecture**: `ConceptNetGraph` now inherits from `ConceptNetTabular`
- **Automatic SQL fallback**: All graph methods fall back to SQL on PGQ failure
- **Complete method parity**: All 13 methods available in both classes
- **SQL implementations**: Added graph methods to `ConceptNetTabular`:
  - `find_shortest_path()` - RECURSIVE CTE implementation
  - `find_related_concepts()` - JOIN with weight ordering
  - `find_common_connections()` - 2-hop JOIN query
  - `analyze_concept_centrality()` - GROUP BY aggregation

### Changed
- Renamed `ConceptNetDB` to `ConceptNetTabular` (alias maintained for compatibility)
- `ConceptNetGraph` now inherits all methods from `ConceptNetTabular`
- Improved data loading with proper schema handling for both `use_memory` modes
- Enhanced fallback mechanism with per-method error handling

### Fixed
- **use_memory mode**: Fixed schema conflicts between cn. prefixed and non-prefixed queries
- Data loading now creates proper views for query compatibility in both modes
- Graph `_execute()` method now properly handles both query styles

### Documentation
- Complete rewrite of README.md with inheritance architecture
- New ARCHITECTURE.md explaining design patterns and implementation
- Updated QUICKSTART.md for new features
- Consolidated redundant documentation files
- Added comprehensive inline code documentation

### Testing
- Updated test suite to verify inheritance
- Added tests for automatic fallback mechanism
- Enhanced compatibility tests for method parity

## [1.0.0] - 2025-10-29

### Initial Release

- Basic ConceptNet interface with two modes
- Tabular mode with SQL queries
- Graph mode with DuckPGQ extension
- 9 core methods for querying ConceptNet
- Comprehensive documentation and examples
- Test suite for both implementations

---

## Version Numbering

- **Major** (X.0.0): Breaking API changes
- **Minor** (0.X.0): New features, backwards compatible
- **Patch** (0.0.X): Bug fixes, no API changes

