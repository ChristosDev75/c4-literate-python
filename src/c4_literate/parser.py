"""
Python AST Parser

Parses Python source files using the Abstract Syntax Tree (AST) to
extract module, class, and function definitions along with their
docstrings.
"""

import ast
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ParsedElement:
    """Represents a parsed code element with its metadata."""
    
    type: str  # 'module', 'class', 'function'
    name: str
    docstring: Optional[str]
    lineno: int
    filepath: Path
    parent: Optional[str] = None  # For nested elements


class PythonParser:
    """
    Parse Python files using AST to extract code structure.
    
    This parser walks the Python Abstract Syntax Tree to find:
    - Module-level docstrings
    - Class definitions and docstrings
    - Function definitions and docstrings
    - Line numbers for error reporting
    """
    
    def __init__(self):
        self.elements: List[ParsedElement] = []
    
    def parse_file(self, filepath: Path) -> List[ParsedElement]:
        """
        Parse a single Python file.
        
        Args:
            filepath: Path to Python file
            
        Returns:
            List of parsed elements
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                source = f.read()
            
            tree = ast.parse(source, filename=str(filepath))
            self.elements = []
            self._walk_tree(tree, filepath)
            return self.elements
            
        except SyntaxError as e:
            print(f"Syntax error in {filepath}: {e}")
            return []
        except Exception as e:
            print(f"Error parsing {filepath}: {e}")
            return []
    
    def parse_directory(self, dirpath: Path) -> List[ParsedElement]:
        """
        Parse all Python files in a directory recursively.
        
        Args:
            dirpath: Path to directory
            
        Returns:
            List of all parsed elements from all files
        """
        all_elements = []
        
        for py_file in dirpath.rglob("*.py"):
            # Skip __pycache__ and hidden directories
            parts = py_file.relative_to(dirpath).parts
            if any(part.startswith('.') or part == '__pycache__' 
                   for part in parts):
                continue
            
            elements = self.parse_file(py_file)
            all_elements.extend(elements)
        
        return all_elements
    
    def _walk_tree(self, tree: ast.AST, filepath: Path,
                   parent: Optional[str] = None):
        """
        Walk the AST tree and extract elements.
        
        Args:
            tree: AST node
            filepath: Source file path
            parent: Parent element name (for nested classes/functions)
        """
        # Module-level docstring
        if isinstance(tree, ast.Module):
            docstring = ast.get_docstring(tree)
            # Always add module, even if no docstring
            self.elements.append(ParsedElement(
                type='module',
                name=str(filepath.stem),
                docstring=docstring,
                lineno=1,
                filepath=filepath,
                parent=None
            ))
        
        # Walk through all nodes
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                docstring = ast.get_docstring(node)
                # Always add class, even if no docstring
                self.elements.append(ParsedElement(
                    type='class',
                    name=node.name,
                    docstring=docstring,
                    lineno=node.lineno,
                    filepath=filepath,
                    parent=parent
                ))
            
            elif isinstance(node, ast.FunctionDef):
                docstring = ast.get_docstring(node)
                # Always add function, even if no docstring
                self.elements.append(ParsedElement(
                    type='function',
                    name=node.name,
                    docstring=docstring,
                    lineno=node.lineno,
                    filepath=filepath,
                    parent=parent
                ))
