"""
Tests for C4 annotation extractor.
"""

import pytest
from pathlib import Path
from c4_literate.parser import PythonParser, ParsedElement
from c4_literate.extractor import AnnotationExtractor


def test_extract_container_annotation():
    """Test extracting @c4-container annotation."""
    element = ParsedElement(
        type='module',
        name='test_module',
        docstring='''
        Module doc.
        
        @c4-container: Test Container
        @c4-technology: Python 3.12
        ''',
        lineno=1,
        filepath=Path('test.py')
    )
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract([element])
    
    # Should find container and technology annotations
    assert len(annotations) == 2
    container_ann = [a for a in annotations if a.type == 'container'][0]
    assert container_ann.value == 'Test Container'


def test_extract_multiline_annotation():
    """Test rejoining multi-line annotations."""
    element = ParsedElement(
        type='module',
        name='test',
        docstring='''
        @c4-description: This is a long description that
                         wraps across multiple lines
        ''',
        lineno=1,
        filepath=Path('test.py')
    )
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract([element])
    
    # Should rejoin into single line
    assert len(annotations) == 1
    # Extra spaces should be normalized
    assert 'This is a long description that wraps' in annotations[0].value


def test_extract_relationship_annotation():
    """Test extracting relationship annotations."""
    element = ParsedElement(
        type='module',
        name='test',
        docstring='''
        @c4-uses: Database - "Stores data" - "SQL"
        ''',
        lineno=1,
        filepath=Path('test.py')
    )
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract([element])
    
    assert len(annotations) == 1
    assert annotations[0].type == 'uses'
    assert 'Database' in annotations[0].value


def test_filter_by_type():
    """Test filtering annotations by type."""
    elements = [
        ParsedElement(
            type='module',
            name='test',
            docstring='@c4-container: C1\n@c4-component: Comp1',
            lineno=1,
            filepath=Path('test.py')
        )
    ]
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract(elements)
    
    containers = extractor.filter_by_type('container')
    components = extractor.filter_by_type('component')
    
    assert len(containers) == 1
    assert len(components) == 1


def test_group_by_element():
    """Test grouping annotations by element."""
    elements = [
        ParsedElement(
            type='module',
            name='mod1',
            docstring='@c4-container: C1\n@c4-technology: Tech1',
            lineno=1,
            filepath=Path('test.py')
        )
    ]
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract(elements)
    grouped = extractor.group_by_element()
    
    # Should have one group with two annotations
    assert len(grouped) == 1
    key = list(grouped.keys())[0]
    assert len(grouped[key]) == 2
