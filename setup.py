"""Setup script for Mantis project."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="mantis",
    version="1.0.0",
    description="A modular Python project for ingesting data from various sources, chunking them intelligently, and indexing into vector stores for semantic search",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Mantis Project",
    author_email="",
    url="https://github.com/yourusername/mantis",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pyyaml>=6.0",
        "numpy>=1.24.0",
        "feedparser>=6.0.10",
        "requests>=2.31.0",
        "faiss-cpu>=1.7.4",
        "sentence-transformers>=2.2.2",
        "torch>=2.0.0",
        "jsonpath-ng>=1.6.0",
    ],
    entry_points={
        "console_scripts": [
            "mantis=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)

