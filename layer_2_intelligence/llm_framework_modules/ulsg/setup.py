"""
ULSG Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ulsg",
    version="2.0.0",
    author="ULSG Compiler",
    description="Universal Logic System Generator - Compile logic specifications into production systems",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Code Generators",
        "Topic :: Software Development :: Compilers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pydantic>=2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4",
            "black>=23.0",
            "mypy>=1.5",
        ],
        "api": [
            "fastapi>=0.104",
            "uvicorn>=0.24",
        ],
    },
    entry_points={
        "console_scripts": [
            "ulsg=ulsg.__main__:main",
        ],
    },
)
