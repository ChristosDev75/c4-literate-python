"""
Tests for Structurizr DSL generator.
"""

import pytest
from c4_literate.extractor import C4Annotation
from c4_literate.model import C4Model
from c4_literate.generator import StructurizrGenerator


def create_simple_model():
    """Helper to create a simple model for testing."""
    annotations = [
        C4Annotation(
            type='container',
            value='API Application',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Python 3.12, FastAPI',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='REST API server',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=3
        ),
    ]
    model = C4Model()
    model.build(annotations)
    return model


def test_generate_string_contains_workspace():
    """Test that generated DSL contains workspace block."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'workspace {' in dsl
    assert dsl.strip().endswith('}')


def test_generate_string_contains_container():
    """Test that generated DSL contains container definition."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'apiApplication = container "API Application"' in dsl
    assert 'technology "Python 3.12, FastAPI"' in dsl
    assert 'description "REST API server"' in dsl


def test_generate_string_contains_views():
    """Test that generated DSL contains views section."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'views {' in dsl
    assert 'systemContext system "SystemContext"' in dsl
    assert 'container system "Containers"' in dsl
    assert 'autoLayout' in dsl


def test_generate_string_contains_styles():
    """Test that generated DSL contains styles section."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'styles {' in dsl
    assert 'element "Person"' in dsl
    assert 'element "Container"' in dsl
    assert 'shape person' in dsl


def test_safe_id_converts_spaces():
    """Test that safe ID converter handles spaces correctly."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)

    assert generator._safe_id('API Application') == 'apiApplication'
    assert generator._safe_id('Database Layer') == 'databaseLayer'
    assert generator._safe_id('Single') == 'single'


def test_safe_id_handles_special_chars():
    """Test that safe ID converter handles special characters."""
    model = create_simple_model()
    generator = StructurizrGenerator(model)

    assert generator._safe_id('Test-Service') == 'testService'
    assert generator._safe_id('API_Gateway') == 'apiGateway'


def test_generate_relationships():
    """Test that relationships are generated correctly."""
    annotations = [
        C4Annotation(
            type='container',
            value='Container A',
            element_type='module',
            element_name='a',
            filepath='a.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Tech A',
            element_type='module',
            element_name='a',
            filepath='a.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='Description A',
            element_type='module',
            element_name='a',
            filepath='a.py',
            lineno=3
        ),
        C4Annotation(
            type='container',
            value='Container B',
            element_type='module',
            element_name='b',
            filepath='b.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Tech B',
            element_type='module',
            element_name='b',
            filepath='b.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='Description B',
            element_type='module',
            element_name='b',
            filepath='b.py',
            lineno=3
        ),
        C4Annotation(
            type='uses',
            value='Container B - "Sends data" - "HTTP"',
            element_type='module',
            element_name='Container A',
            filepath='a.py',
            lineno=4
        ),
    ]

    model = C4Model()
    model.build(annotations)

    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'containerA -> containerB "Sends data" "HTTP"' in dsl


def test_generate_person():
    """Test that persons are generated correctly."""
    annotations = [
        C4Annotation(
            type='container',
            value='API',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Python',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='API',
            element_type='module',
            element_name='api',
            filepath='api.py',
            lineno=3
        ),
        C4Annotation(
            type='used-by-person',
            value='End User - "Uses the API" - "HTTPS"',
            element_type='module',
            element_name='API',
            filepath='api.py',
            lineno=4
        ),
    ]

    model = C4Model()
    model.build(annotations)

    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    assert 'endUser = person "End User"' in dsl
    assert 'endUser -> api' in dsl


def test_generate_component_views():
    """Test that component views reference containers, not system."""
    annotations = [
        C4Annotation(
            type='container',
            value='Web App',
            element_type='module',
            element_name='webapp',
            filepath='webapp.py',
            lineno=1
        ),
        C4Annotation(
            type='technology',
            value='Python',
            element_type='module',
            element_name='webapp',
            filepath='webapp.py',
            lineno=2
        ),
        C4Annotation(
            type='description',
            value='Web application',
            element_type='module',
            element_name='webapp',
            filepath='webapp.py',
            lineno=3
        ),
        C4Annotation(
            type='component',
            value='Auth Service',
            element_type='class',
            element_name='AuthService',
            filepath='webapp.py',
            lineno=10
        ),
        C4Annotation(
            type='technology',
            value='JWT',
            element_type='class',
            element_name='AuthService',
            filepath='webapp.py',
            lineno=11
        ),
    ]

    model = C4Model()
    model.build(annotations)

    generator = StructurizrGenerator(model)
    dsl = generator.generate_string()

    # Component view should reference container, not system
    assert 'component webApp "webAppComponents"' in dsl
    # Should NOT have invalid system reference
    assert 'component system "Components"' not in dsl
