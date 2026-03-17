from setuptools import setup, find_packages

setup(
    name="madeira-memory",
    version="0.1.0",
    description="Persistent memory system for LLM agents with lesson learning and context retrieval",
    author="Darrell Best",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
    ],
    extras_require={
        "transformers": ["sentence-transformers>=2.2.0"],
    },
    python_requires=">=3.8",
)
