"""
Full parse benchmark script.

Run:
    python scripts/benchmark_parsing.py
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from examples.benchmark import benchmark_extraction

if __name__ == "__main__":
    benchmark_extraction(runs=1000)
