from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
long_description = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")

setup(
    name="ffap",
    version="1.0.0",
    description="Failure-First Architecture Pack - Constitutional foundation for production-grade failure handling",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="FFAP Core Team",
    url="https://github.com/your-org/ffap",
    project_urls={
        "Documentation": "https://github.com/your-org/ffap#readme",
        "Source": "https://github.com/your-org/ffap",
        "Issues": "https://github.com/your-org/ffap/issues",
    },
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(exclude=["tests", "examples", "schemas", "docs"]),
    include_package_data=True,
    install_requires=[
        # Zero external dependencies - pure Python stdlib
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "pytest-asyncio>=0.20.0",
            "black>=22.0.0",
            "mypy>=0.950",
            "flake8>=4.0.0",
        ],
        "docs": [
            "sphinx>=4.0",
            "sphinx-rtd-theme>=1.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: No Input/Output (Daemon)",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Networking",
        "Topic :: Utilities",
    ],
    keywords=[
        "failure-handling",
        "resilience",
        "reliability",
        "recovery",
        "chaos-engineering",
        "observability",
        "architecture",
    ],
)
