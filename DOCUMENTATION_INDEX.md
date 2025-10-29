# ConceptNet Toolkit - Documentation Index

Welcome to the ConceptNet Toolkit! This guide will help you find the right documentation.

## Quick Navigation

### 🚀 Getting Started
1. **[README.md](README.md)** - Start here! Complete overview and API reference
2. **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes
3. **[INSTALLATION.md](INSTALLATION.md)** - Installation and troubleshooting

### 📚 Learning More
4. **[EXAMPLES.md](EXAMPLES.md)** - 13 detailed examples covering all use cases
5. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Design patterns and implementation details

### 📝 Reference
6. **[CHANGELOG.md](CHANGELOG.md)** - Version history and changes

## Documentation Structure

```
conceptnet/
├── README.md              Main documentation - API, features, examples
├── QUICKSTART.md          5-minute quick start guide
├── INSTALLATION.md        Setup, requirements, troubleshooting
├── EXAMPLES.md            Detailed usage examples (13 patterns)
├── ARCHITECTURE.md        Technical design and implementation
├── CHANGELOG.md           Version history
└── demo.py               Interactive demo script
```

## Reading Path by Role

### For New Users
1. **README.md** - Understand what it does
2. **QUICKSTART.md** - Try basic examples
3. **EXAMPLES.md** - Learn common patterns
4. **INSTALLATION.md** - If you hit issues

### For Developers
1. **README.md** - API reference
2. **ARCHITECTURE.md** - Design patterns
3. **EXAMPLES.md** - Implementation patterns
4. **CHANGELOG.md** - What changed

### For Contributors
1. **ARCHITECTURE.md** - Understand the design
2. **README.md** - API contracts
3. **tests/** - Test suite
4. **CHANGELOG.md** - Version management

## Key Concepts

### Two Modes, One API
- **Tabular Mode**: Pure SQL, always works
- **Graph Mode**: PGQ optimizations + automatic SQL fallback

### Inheritance Architecture
```
ConceptNetTabular (base - SQL)
    ↓ inherits
ConceptNetGraph (derived - PGQ + fallback)
```

### Automatic Fallback
Graph methods automatically fall back to SQL on any failure.

## Quick Links

- **Try it**: `python conceptnet/demo.py`
- **Test it**: `pytest conceptnet/tests/ -v`
- **Use it**: See QUICKSTART.md
- **Extend it**: See ARCHITECTURE.md

## Documentation Updates

**Version 2.0.0** (2025-10-29):
- ✅ Consolidated from 12 files to 6 focused documents
- ✅ Added inheritance architecture documentation
- ✅ Updated all examples for new features
- ✅ Added CHANGELOG for version tracking

## Getting Help

1. Check **INSTALLATION.md** for common issues
2. Read **EXAMPLES.md** for usage patterns
3. See **ARCHITECTURE.md** for design questions
4. Check **CHANGELOG.md** for recent changes

---

**Happy coding!** 🎉
