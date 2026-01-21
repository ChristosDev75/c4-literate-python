"""
Command Line Interface for C4 Literate Python

Provides commands to tangle Python code into C4 diagrams.
"""

import sys
import argparse
from pathlib import Path
from .parser import PythonParser
from .extractor import AnnotationExtractor
from .model import C4Model
from .generator import StructurizrGenerator


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Generate C4 diagrams from literate Python code',
        prog='c4-literate'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Tangle command
    tangle_parser = subparsers.add_parser(
        'tangle',
        help='Generate Structurizr DSL from Python code'
    )
    tangle_parser.add_argument(
        'path',
        type=str,
        help='Path to Python file or directory'
    )
    tangle_parser.add_argument(
        '-o', '--output',
        type=str,
        default='workspace.dsl',
        help='Output DSL file (default: workspace.dsl)'
    )
    
    # Validate command
    validate_parser = subparsers.add_parser(
        'validate',
        help='Validate C4 annotations without generating'
    )
    validate_parser.add_argument(
        'path',
        type=str,
        help='Path to Python file or directory'
    )
    
    # Extract command (debug)
    extract_parser = subparsers.add_parser(
        'extract',
        help='Extract and display C4 annotations'
    )
    extract_parser.add_argument(
        'path',
        type=str,
        help='Path to Python file or directory'
    )
    extract_parser.add_argument(
        '--format',
        choices=['text', 'json'],
        default='text',
        help='Output format'
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == 'tangle':
        tangle_command(args.path, args.output)
    elif args.command == 'validate':
        validate_command(args.path)
    elif args.command == 'extract':
        extract_command(args.path, args.format)


def tangle_command(path: str, output: str):
    """
    Tangle command: Generate Structurizr DSL.
    
    Args:
        path: Path to Python source
        output: Output DSL file path
    """
    print(f"Tangling Python code from: {path}")
    
    # Parse Python files
    parser = PythonParser()
    path_obj = Path(path)
    
    if path_obj.is_file():
        elements = parser.parse_file(path_obj)
    else:
        elements = parser.parse_directory(path_obj)
    
    print(f"Found {len(elements)} code elements")
    
    # Extract C4 annotations
    extractor = AnnotationExtractor()
    annotations = extractor.extract(elements)
    
    print(f"Extracted {len(annotations)} C4 annotations")
    
    # Build C4 model
    model = C4Model()
    model.build(annotations)
    
    print(f"Built model with {len(model.containers)} containers, "
          f"{len(model.components)} components")
    
    # Validate model
    errors = model.validate()
    if errors:
        print("\nValidation warnings:")
        for error in errors:
            print(f"  - {error}")
        print()
    
    # Generate Structurizr DSL
    generator = StructurizrGenerator(model)
    generator.generate(output)
    
    print(f"Generated Structurizr DSL: {output}")
    print("\nTo view diagrams:")
    print("  1. Install Structurizr Lite (Docker):")
    print("     docker pull structurizr/lite")
    print("  2. Run with your workspace:")
    print(f"     docker run -p 8080:8080 -v $(pwd):/usr/local/"
          f"structurizr structurizr/lite")
    print("  3. Open http://localhost:8080")


def validate_command(path: str):
    """
    Validate command: Check annotations without generating.
    
    Args:
        path: Path to Python source
    """
    print(f"Validating C4 annotations in: {path}")
    
    # Parse and extract
    parser = PythonParser()
    path_obj = Path(path)
    
    if path_obj.is_file():
        elements = parser.parse_file(path_obj)
    else:
        elements = parser.parse_directory(path_obj)
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract(elements)
    
    # Build and validate model
    model = C4Model()
    model.build(annotations)
    
    errors = model.validate()
    
    if errors:
        print(f"\nFound {len(errors)} validation issues:\n")
        for error in errors:
            print(f"  ❌ {error}")
        sys.exit(1)
    else:
        print("\n✅ All annotations valid!")
        print(f"   Containers: {len(model.containers)}")
        print(f"   Components: {len(model.components)}")
        print(f"   Relationships: {len(model.relationships)}")


def extract_command(path: str, format: str):
    """
    Extract command: Show extracted annotations (debug).
    
    Args:
        path: Path to Python source
        format: Output format (text or json)
    """
    # Parse and extract
    parser = PythonParser()
    path_obj = Path(path)
    
    if path_obj.is_file():
        elements = parser.parse_file(path_obj)
    else:
        elements = parser.parse_directory(path_obj)
    
    extractor = AnnotationExtractor()
    annotations = extractor.extract(elements)
    
    if format == 'text':
        print(f"\nExtracted {len(annotations)} C4 annotations:\n")
        for ann in annotations:
            print(f"@c4-{ann.type}: {ann.value}")
            print(f"  Element: {ann.element_type} '{ann.element_name}'")
            print(f"  Location: {ann.filepath}:{ann.lineno}")
            print()
    
    elif format == 'json':
        import json
        data = [
            {
                'type': ann.type,
                'value': ann.value,
                'element_type': ann.element_type,
                'element_name': ann.element_name,
                'filepath': ann.filepath,
                'lineno': ann.lineno
            }
            for ann in annotations
        ]
        print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
