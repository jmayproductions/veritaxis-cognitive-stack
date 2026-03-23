# setup.py - Standard Python packaging

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="graceful-degradation-engine",
    version="1.7.0",
    author="Reliability Engineering Team",
    description="Production-ready reliability module for LLM SaaS and APIs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    license="MIT",
    url="https://github.com/your-org/graceful-degradation-engine",
    packages=find_packages(),
    python_requires=">=3.11",
    
    # Core dependencies: ZERO
    install_requires=[],
    
    # Optional dependencies for enhanced features
    extras_require={
        "fastapi": ["fastapi>=0.95.0", "uvicorn>=0.20.0"],
        "yaml": ["PyYAML>=6.0"],
        "llm": ["openai>=1.0.0", "anthropic>=0.7.0"],
        "metrics": ["prometheus-client>=0.17.0"],
        "tracing": [
            "opentelemetry-api>=1.15.0",
            "opentelemetry-sdk>=1.15.0",
        ],
        "dev": [
            "pytest>=7.0",
            "black>=23.0",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
    },
    
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Monitoring",
        "Topic :: Internet :: WWW/HTTP",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    
    keywords="reliability degradation graceful llm api monitoring",
    project_urls={
        "Documentation": "https://github.com/your-org/graceful-degradation-engine/wiki",
        "Source": "https://github.com/your-org/graceful-degradation-engine",
        "Issues": "https://github.com/your-org/graceful-degradation-engine/issues",
    },
)
