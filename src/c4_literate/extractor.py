"""
C4 Annotation Extractor

Extracts C4 model annotations from Python docstrings and processes
them into structured data.
"""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from .parser import ParsedElement


@dataclass
class C4Annotation:
    """Represents a single C4 annotation extracted from code."""
    
    type: str  # e.g., 'container', 'component', 'uses'
    value: str  # The annotation value/content
    element_type: str  # 'module', 'class', 'function'
    element_name: str
    filepath: str
    lineno: int
    attributes: Dict[str, str] = field(default_factory=dict)


class AnnotationExtractor:
    """
    Extract C4 annotations from parsed Python elements.
    
    Processes docstrings to find @c4-* annotations and parse their
    values according to the schema.
    """
    
    # Regex pattern for C4 annotations
    # Allows whitespace after newline to handle indented docstrings
    C4_PATTERN = re.compile(
        r'@c4-([\w-]+):\s*(.+?)(?=\n\s*@c4-|\n\n|\Z)',
        re.DOTALL
    )
    
    def __init__(self):
        self.annotations: List[C4Annotation] = []
    
    def extract(self, elements: List[ParsedElement]) -> List[C4Annotation]:
        """
        Extract C4 annotations from parsed elements.
        
        Args:
            elements: List of parsed code elements
            
        Returns:
            List of extracted C4 annotations
        """
        self.annotations = []
        
        for element in elements:
            if element.docstring:
                self._extract_from_docstring(
                    element.docstring,
                    element
                )
        
        return self.annotations
    
    def _extract_from_docstring(self, docstring: str,
                                 element: ParsedElement):
        """
        Extract C4 annotations from a docstring.
        
        Args:
            docstring: The docstring text
            element: The code element this docstring belongs to
        """
        # Find all @c4-* annotations
        matches = self.C4_PATTERN.finditer(docstring)
        
        for match in matches:
            annotation_type = match.group(1)  # e.g., 'container'
            annotation_value = match.group(2).strip()
            
            # Handle multi-line annotations (rejoin wrapped lines)
            annotation_value = self._rejoin_multiline(annotation_value)
            
            annotation = C4Annotation(
                type=annotation_type,
                value=annotation_value,
                element_type=element.type,
                element_name=element.name,
                filepath=str(element.filepath),
                lineno=element.lineno
            )
            
            self.annotations.append(annotation)
    
    def _rejoin_multiline(self, text: str) -> str:
        """
        Rejoin multi-line annotation text into single line.
        
        This handles cases where annotations are wrapped at 79
        characters for PEP8 compliance. We rejoin them for cleaner
        DSL generation.
        
        Args:
            text: Potentially multi-line annotation text
            
        Returns:
            Single-line text with extra whitespace normalized
        """
        # Split into lines
        lines = text.split('\n')
        
        # Strip leading/trailing whitespace from each line
        lines = [line.strip() for line in lines]
        
        # Join with single space
        rejoined = ' '.join(lines)
        
        # Normalize multiple spaces to single space
        rejoined = re.sub(r'\s+', ' ', rejoined)
        
        return rejoined
    
    def group_by_element(self) -> Dict[str, List[C4Annotation]]:
        """
        Group annotations by the element they belong to.
        
        Returns:
            Dictionary mapping element names to their annotations
        """
        grouped: Dict[str, List[C4Annotation]] = {}
        
        for annotation in self.annotations:
            key = f"{annotation.filepath}::{annotation.element_name}"
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(annotation)
        
        return grouped
    
    def filter_by_type(self, annotation_type: str) -> List[C4Annotation]:
        """
        Filter annotations by type.
        
        Args:
            annotation_type: Type to filter by (e.g., 'container')
            
        Returns:
            List of annotations of that type
        """
        return [a for a in self.annotations if a.type == annotation_type]
