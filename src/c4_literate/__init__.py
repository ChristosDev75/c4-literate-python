"""
C4 Literate Python - Generate C4 diagrams from literate Python code.

This package provides tools to extract C4 model annotations from Python
source code and generate Structurizr DSL for creating architecture
diagrams.
"""

__version__ = "0.9.0"
__author__ = "C4 Literate Python Contributors"
__license__ = "MIT"

from .parser import PythonParser
from .extractor import AnnotationExtractor
from .model import C4Model
from .generator import StructurizrGenerator

__all__ = [
    "PythonParser",
    "AnnotationExtractor",
    "C4Model",
    "StructurizrGenerator",
]
