"""
Tests for C4 model builder.
"""

import pytest
from pathlib import Path
from c4_literate.extractor import C4Annotation
from c4_literate.model import C4Model


def test_build_container():
    """Test building a container from annotations."""
    annotations = [
        C4Annotation(
            type='container',
            value='Test Container',
            element_type='module',
            element_name='test',
            filepath='test.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Python 3.12',
            element_type='module',
            element_name='test',
            filepath='test.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='A test container',
            element_type='module',
            element_name='test',
            filepath='test.py',
            lineno=3
        )
    ]
    
    model = C4Model()
    model.build(annotations)
    
    assert len(model.containers) == 1
    container = model.containers['Test Container']
    assert container.technology == 'Python 3.12'
    assert container.description == 'A test container'


def test_build_relationship():
    """Test building relationships."""
    annotations = [
        C4Annotation(
            type='container',
            value='Container A',
            element_type='module',
            element_name='A',
            filepath='a.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Tech A',
            element_type='module',
            element_name='A',
            filepath='a.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='Container A desc',
            element_type='module',
            element_name='A',
            filepath='a.py',
            lineno=3
        ),
        C4Annotation(
            type='uses',
            value='Container B - "Does something" - "HTTP"',
            element_type='module',
            element_name='Container A',
            filepath='a.py',
            lineno=4
        ),
        C4Annotation(
            type='container',
            value='Container B',
            element_type='module',
            element_name='B',
            filepath='b.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Tech B',
            element_type='module',
            element_name='B',
            filepath='b.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='Container B desc',
            element_type='module',
            element_name='B',
            filepath='b.py',
            lineno=3
        )
    ]
    
    model = C4Model()
    model.build(annotations)
    
    assert len(model.relationships) >= 1
    rel = model.relationships[0]
    assert rel.source == 'Container A'
    assert rel.destination == 'Container B'
    assert rel.description == 'Does something'


def test_validate_missing_technology():
    """Test validation catches missing technology."""
    annotations = [
        C4Annotation(
            type='container',
            value='Test Container',
            element_type='module',
            element_name='test',
            filepath='test.py',
            lineno=1
        ),
        C4Annotation(
            type='description',
            value='A test',
            element_type='module',
            element_name='test',
            filepath='test.py',
            lineno=2
        )
    ]
    
    model = C4Model()
    model.build(annotations)
    
    errors = model.validate()
    # Should report missing technology
    assert any('technology' in e.lower() for e in errors)


def test_parse_relationship_format():
    """Test parsing relationship string format."""
    model = C4Model()
    
    # Three-part format
    result = model._parse_relationship(
        'Target - "Description" - "Technology"'
    )
    assert result == ('Target', 'Description', 'Technology')
    
    # Two-part format (for calls)
    result = model._parse_relationship('Target - "Description"')
    assert result == ('Target', 'Description', '')
    
    # With module path in parens
    result = model._parse_relationship(
        'Target (module.path) - "Desc" - "Tech"'
    )
    assert result[0] == 'Target'
