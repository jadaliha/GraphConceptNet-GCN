"""
Setup script for ConceptNet package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="conceptnet-toolkit",
    version="1.0.0",
    author="ConceptNet Toolkit Contributors",
    description="Clean, unified interface for querying ConceptNet knowledge graph using DuckDB",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/conceptnet-toolkit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Database",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "duckdb>=0.9.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/yourusername/conceptnet-toolkit/issues",
        "Source": "https://github.com/yourusername/conceptnet-toolkit",
    },
)

