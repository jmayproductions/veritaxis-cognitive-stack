#!/usr/bin/env python
"""
DecisionOS - Intelligent Conflict Resolution Engine

A comprehensive 8-layer decision system with truth-preserving ML observation.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="conflict-resolution",
    version="1.0.0",
    author="DecisionOS Team",
    description="8-layer intelligent conflict resolution and decision engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/conflict-resolution",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries",
    ],
    python_requires=">=3.11",
    install_requires=[
        # Add dependencies as needed
    ],
    extras_require={
        "dev": ["pytest>=7.0", "pytest-cov>=4.0"],
    },
)
