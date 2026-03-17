from setuptools import setup, find_packages

setup(
    name="echo-memory",
    version="0.1.0",
    description="ECHO - Experience & Context History Optimizer. Persistent memory for LLM agents.",
    author="Darrell Best",
    url="https://github.com/DarrellBest/echo",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
    ],
    extras_require={
        "transformers": ["sentence-transformers>=2.2.0"],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
