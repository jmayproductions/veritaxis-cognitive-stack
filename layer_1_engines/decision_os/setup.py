"""
DecisionOS Setup
================

Production-grade deterministic decision engine.

For installation:
    pip install decisionos

For development:
    pip install -e ".[dev]"

For enterprise features:
    Contact enterprise@decisionos.dev
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="decisionos",
    version="1.0.0",
    author="ITT++ Team",
    author_email="team@decisionos.dev",
    description="Production-grade deterministic decision engine for mission-critical applications",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/decisionos/decisionos",
    project_urls={
        "Documentation": "https://docs.decisionos.dev",
        "Source": "https://github.com/decisionos/decisionos",
        "Issues": "https://github.com/decisionos/decisionos/issues",
    },
    packages=find_packages(exclude=["tests", "tests.*", "docs", "docs.*"]),
    package_data={
        "decisionos": ["py.typed"],
    },
    python_requires=">=3.9",
    install_requires=[
        # Zero external dependencies - pure Python stdlib
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "isort>=5.0",
            "mypy>=1.0",
        ],
        "enterprise": [
            # Enterprise features require license validation
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Legal Industry",
        "License :: OSI Approved :: Apache Software License",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Typing :: Typed",
    ],
    keywords=[
        "decision-engine",
        "deterministic",
        "audit-trail",
        "explainable-ai",
        "conflict-resolution",
        "adversarial-defense",
        "governance",
    ],
    entry_points={
        "console_scripts": [
            "decisionos=decisionos.cli:main",
        ],
    },
)
