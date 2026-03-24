"""
Setup configuration for Assumption-to-System Translator (AST)

Install: pip install -e .
Install with dev dependencies: pip install -e ".[dev]"
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="assumption-to-system-translator",
    version="7.0.0",
    author="Stack Template",
    author_email="dev@stacktemplate.com",
    description="Transform messy product ideas into validated system contracts with AST",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/assumption-to-system-translator",
    project_urls={
        "Bug Tracker": "https://github.com/your-org/assumption-to-system-translator/issues",
        "Documentation": "https://github.com/your-org/assumption-to-system-translator/wiki",
        "Source Code": "https://github.com/your-org/assumption-to-system-translator",
    },
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "anthropic>=0.7.0",
        "python-dotenv>=0.19.0",
        "pydantic>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "isort>=5.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
            "pre-commit>=2.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "ast=assumption_to_system_translator.workflow_cli:main",
        ]
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Office/Business",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    keywords="assumptions system design failure recovery degradation telemetry contracts",
)
