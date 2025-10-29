# ConceptNet Toolkit - Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- ConceptNet database file (`conceptnet.db`)

## Installation Steps

### Step 1: Install the Package

```bash
cd /home/mahdi/codes/new-text-factory/conceptnet
pip install -e .
```

The `-e` flag installs in "editable" mode, which is useful for development.

### Step 2: Verify Installation

```python
# Test import
python -c "from conceptnet import conceptnet_tabular, conceptnet_graph; print('✓ Package installed successfully!')"
```

### Step 3: Install Development Dependencies (Optional)

For running tests and development:

```bash
pip install -e .[dev]
```

This installs:
- pytest (testing framework)
- pytest-cov (code coverage)

## Quick Verification

### Test 1: Tabular Mode

```python
from conceptnet import conceptnet_tabular as conceptnet

# Adjust path to your conceptnet.db
conceptnet.load('en', db_path='../conceptnet_graph/conceptnet.db')

# Quick test
synonyms = conceptnet.get_synonyms('happy', limit=5)
print(f"Synonyms: {synonyms}")

# Should print something like: Synonyms: ['glad', 'joyful', ...]
```

### Test 2: Graph Mode

```python
from conceptnet import conceptnet_graph as conceptnet

# Load with graph capabilities
conceptnet.load('en', db_path='../conceptnet_graph/conceptnet.db', verbose=False)

# Quick test
connections = conceptnet.find_common_connections('cat', 'dog', limit=3)
print(f"Found {len(connections)} connections")

# Should print: Found X connections
```

### Test 3: Run Demo Script

```bash
python conceptnet/demo.py
```

This will run a comprehensive demo of both modes.

### Test 4: Run Test Suite

```bash
pytest conceptnet/tests/ -v
```

Expected output:
```
test_compatibility.py::TestBasicCompatibility::test_get_db_access PASSED
test_compatibility.py::TestBasicCompatibility::test_sql_execution PASSED
...
```

## Troubleshooting

### Import Error: No module named 'conceptnet'

**Solution**: Make sure you're in the correct directory and package is installed:
```bash
cd /home/mahdi/codes/new-text-factory/conceptnet
pip install -e .
```

### FileNotFoundError: Database file not found

**Problem**: The `conceptnet.db` file path is incorrect.

**Solution**: Update the path in your code:
```python
# Find where your conceptnet.db is located
import os
db_path = '/home/mahdi/codes/new-text-factory/conceptnet_graph/conceptnet.db'
print(f"Database exists: {os.path.exists(db_path)}")

# Use the correct path
conceptnet.load('en', db_path=db_path)
```

### DuckDB PGQ Extension Error (Graph Mode)

**Problem**: DuckPGQ extension not available.

**Solution**: Install/update DuckDB:
```bash
pip install --upgrade duckdb
```

Then test:
```python
import duckdb
con = duckdb.connect()
con.execute("INSTALL duckpgq FROM community")
con.execute("LOAD duckpgq")
print("✓ DuckPGQ extension loaded")
```

### Test Failures

**Problem**: Tests fail with database errors.

**Solution**: Update the database path in test files:
```python
# Edit conceptnet/tests/test_*.py
# Change this line:
cls.db_path = Path(__file__).parent.parent.parent / "conceptnet_graph" / "conceptnet.db"

# To your actual database path:
cls.db_path = Path("/actual/path/to/conceptnet.db")
```

## Uninstallation

```bash
pip uninstall conceptnet-toolkit
```

## Directory Structure After Installation

```
/home/mahdi/codes/new-text-factory/
├── conceptnet/                          # Your new package
│   ├── __init__.py
│   ├── conceptnet_tabular.py
│   ├── conceptnet_graph.py
│   ├── core/
│   ├── tests/
│   ├── README.md
│   └── ...
│
└── conceptnet_graph/                    # Original vibe coding work
    ├── conceptnet.db                    # Database file
    ├── conceptnet_duckdb_utils.py      # Original files (preserved)
    └── ...
```

## Usage After Installation

Once installed, you can use the package from anywhere:

```python
# From any Python script or notebook
from conceptnet import conceptnet_tabular as conceptnet

conceptnet.load('en', db_path='/path/to/conceptnet.db')
synonyms = conceptnet.get_synonyms('happy')
```

## Environment Setup (Recommended)

For a clean environment:

```bash
# Create virtual environment
python -m venv conceptnet_env

# Activate it
source conceptnet_env/bin/activate  # Linux/Mac
# or
conceptnet_env\Scripts\activate     # Windows

# Install package
cd /home/mahdi/codes/new-text-factory/conceptnet
pip install -e .[dev]

# Verify
python -c "from conceptnet import conceptnet_tabular; print('✓ Ready!')"
```

## Next Steps

1. ✓ Package installed
2. → Read [QUICKSTART.md](QUICKSTART.md) for basic usage
3. → Run [demo.py](demo.py) to see it in action
4. → Explore [EXAMPLES.md](EXAMPLES.md) for detailed examples
5. → Check [README.md](README.md) for complete API reference

## Support

If you encounter issues:

1. Check the [README.md](README.md) troubleshooting section
2. Verify database path is correct
3. Ensure DuckDB version is 0.9.0+
4. Run tests to identify specific failures

## Quick Reference

| Command | Purpose |
|---------|---------|
| `pip install -e .` | Install package |
| `pip install -e .[dev]` | Install with dev dependencies |
| `python conceptnet/demo.py` | Run demo |
| `pytest conceptnet/tests/ -v` | Run tests |
| `python -c "from conceptnet import conceptnet_tabular"` | Test import |

