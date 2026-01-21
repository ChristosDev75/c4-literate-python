"""
Tests for Python AST parser.
"""

import pytest
from pathlib import Path
from c4_literate.parser import PythonParser, ParsedElement


def test_parse_module_docstring(tmp_path):
    """Test parsing module-level docstring."""
    # Create test file
    test_file = tmp_path / "test_module.py"
    test_file.write_text('''
"""
Module docstring with C4 annotations.

@c4-container: Test Container
"""

def some_function():
    pass
''')
    
    parser = PythonParser()
    elements = parser.parse_file(test_file)
    
    # Should find module element
    assert len(elements) >= 1
    module_element = [e for e in elements if e.type == 'module'][0]
    assert '@c4-container' in module_element.docstring


def test_parse_class_docstring(tmp_path):
    """Test parsing class docstring."""
    test_file = tmp_path / "test_class.py"
    test_file.write_text('''
class TestClass:
    """
    Class docstring.
    
    @c4-component: Test Component
    """
    pass
''')
    
    parser = PythonParser()
    elements = parser.parse_file(test_file)
    
    # Should find class element
    class_elements = [e for e in elements if e.type == 'class']
    assert len(class_elements) == 1
    assert class_elements[0].name == 'TestClass'
    assert '@c4-component' in class_elements[0].docstring


def test_parse_function_docstring(tmp_path):
    """Test parsing function docstring."""
    test_file = tmp_path / "test_func.py"
    test_file.write_text('''
def test_function():
    """
    Function docstring.
    
    @c4-operation: test_op
    """
    pass
''')
    
    parser = PythonParser()
    elements = parser.parse_file(test_file)
    
    # Should find function element
    func_elements = [e for e in elements if e.type == 'function']
    assert len(func_elements) == 1
    assert func_elements[0].name == 'test_function'
    assert '@c4-operation' in func_elements[0].docstring


def test_parse_directory(tmp_path):
    """Test parsing entire directory."""
    # Create multiple files
    (tmp_path / "file1.py").write_text('"""Doc1"""\npass')
    (tmp_path / "file2.py").write_text('"""Doc2"""\npass')
    (tmp_path / "subdir").mkdir()
    (tmp_path / "subdir" / "file3.py").write_text('"""Doc3"""\npass')
    
    parser = PythonParser()
    elements = parser.parse_directory(tmp_path)
    
    # Should find all modules
    module_elements = [e for e in elements if e.type == 'module']
    assert len(module_elements) == 3


def test_skip_pycache(tmp_path):
    """Test that __pycache__ directories are skipped."""
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "test.pyc").write_text("compiled")
    (tmp_path / "real.py").write_text('"""Doc"""\npass')
    
    parser = PythonParser()
    elements = parser.parse_directory(tmp_path)
    
    # Should only find real.py
    assert len(elements) == 1
    assert elements[0].filepath.name == "real.py"
