"""
C4 Model Builder

Builds an internal representation of the C4 model from extracted
annotations. This model can then be transformed into various output
formats (Structurizr DSL, diagrams, etc.).
"""

from typing import List, Dict, Set, Optional
from dataclasses import dataclass, field
from .extractor import C4Annotation


@dataclass
class C4Container:
    """Represents a C4 container."""
    name: str
    technology: str
    description: str
    responsibilities: List[str] = field(default_factory=list)
    filepath: str = ""


@dataclass
class C4Component:
    """Represents a C4 component within a container."""
    name: str
    technology: str
    description: str = ""
    container: Optional[str] = None
    filepath: str = ""
    parent_container_name: Optional[str] = None  # Track which container


@dataclass
class C4Relationship:
    """Represents a relationship between C4 elements."""
    source: str
    destination: str
    description: str
    technology: str = ""
    relationship_type: str = "uses"  # 'uses', 'calls', etc.


@dataclass
class C4Person:
    """Represents an external actor (person)."""
    name: str
    description: str = ""


@dataclass
class C4Operation:
    """Represents a significant operation/function within a component or container."""
    name: str
    element_name: str  # The actual function name in code
    filepath: str = ""
    parent_container_name: Optional[str] = None


class C4Model:
    """
    Internal representation of a C4 model.
    
    Builds the model from extracted annotations and provides methods
    to query and validate the model.
    """
    
    def __init__(self):
        self.containers: Dict[str, C4Container] = {}
        self.components: Dict[str, C4Component] = {}
        self.relationships: List[C4Relationship] = []
        self.persons: Dict[str, C4Person] = {}
        self.operations: Dict[str, C4Operation] = {}
        # Map Python element names to C4 names
        self.element_name_map: Dict[str, str] = {}
    
    def build(self, annotations: List[C4Annotation]) -> 'C4Model':
        """
        Build the C4 model from annotations.
        
        Args:
            annotations: List of extracted C4 annotations
            
        Returns:
            Self (for chaining)
        """
        # First pass: Create containers and components
        for annotation in annotations:
            if annotation.type == 'container':
                self._process_container(annotation, annotations)
            elif annotation.type == 'component':
                self._process_component(annotation, annotations)
            elif annotation.type == 'operation':
                self._process_operation(annotation)

        # Assign components to containers based on same filepath
        self._assign_components_to_containers()

        # Second pass: Create relationships
        for annotation in annotations:
            if annotation.type in ('uses', 'used-by', 'used-by-person',
                                   'calls'):
                self._process_relationship(annotation)
        
        return self
    
    def _assign_components_to_containers(self):
        """
        Assign components to containers based on filepath proximity.
        
        Strategy: A component belongs to a container if they share the
        same filepath.
        """
        # Build filepath to container mapping
        filepath_to_container = {}
        for name, container in self.containers.items():
            filepath_to_container[container.filepath] = name
        
        # Assign components
        for name, component in self.components.items():
            if component.filepath in filepath_to_container:
                component.parent_container_name = \
                    filepath_to_container[component.filepath]
            else:
                # If no match, assign to first container as fallback
                if self.containers:
                    first_container = list(self.containers.keys())[0]
                    component.parent_container_name = first_container
    
    def _process_container(self, annotation: C4Annotation,
                           all_annotations: List[C4Annotation]):
        """Process a container annotation."""
        name = annotation.value
        
        # Track mapping from element name to C4 name
        self.element_name_map[annotation.element_name] = name
        
        # Find associated attributes
        tech = self._find_attribute(
            all_annotations, annotation, 'technology'
        )
        desc = self._find_attribute(
            all_annotations, annotation, 'description'
        )
        resp_text = self._find_attribute(
            all_annotations, annotation, 'responsibilities'
        )
        
        # Parse responsibilities list
        responsibilities = []
        if resp_text:
            # Split by newlines and extract list items
            lines = resp_text.split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('-'):
                    responsibilities.append(line[1:].strip())
        
        container = C4Container(
            name=name,
            technology=tech or "Unknown",
            description=desc or "",
            responsibilities=responsibilities,
            filepath=annotation.filepath
        )
        
        self.containers[name] = container
    
    def _process_component(self, annotation: C4Annotation,
                           all_annotations: List[C4Annotation]):
        """Process a component annotation."""
        name = annotation.value
        
        # Track mapping from element name to C4 name
        self.element_name_map[annotation.element_name] = name
        
        tech = self._find_attribute(
            all_annotations, annotation, 'technology'
        )
        desc = self._find_attribute(
            all_annotations, annotation, 'description'
        )
        
        component = C4Component(
            name=name,
            technology=tech or "Unknown",
            description=desc or "",
            filepath=annotation.filepath
        )
        
        self.components[name] = component

    def _process_operation(self, annotation: C4Annotation):
        """Process an operation annotation."""
        name = annotation.value

        # Track mapping from element name to C4 name
        self.element_name_map[annotation.element_name] = name

        # Find the parent container for this operation based on filepath
        parent_container_name = None
        for container_name, container in self.containers.items():
            if container.filepath == annotation.filepath:
                parent_container_name = container_name
                break

        operation = C4Operation(
            name=name,
            element_name=annotation.element_name,
            filepath=annotation.filepath,
            parent_container_name=parent_container_name
        )

        self.operations[name] = operation

    def _process_relationship(self, annotation: C4Annotation):
        """Process a relationship annotation."""
        # Parse relationship format:
        # "Target - "Description" - "Technology""
        # or "Target - "Description"" for calls
        
        value = annotation.value
        
        # Map element name to C4 name
        source_elem_name = annotation.element_name
        source_c4_name = self.element_name_map.get(source_elem_name,
                                                     source_elem_name)
        
        # Handle @c4-used-by-person specially
        if annotation.type == 'used-by-person':
            parts = self._parse_relationship(value)
            if parts:
                person_name, desc, tech = parts
                # Create person if doesn't exist
                if person_name not in self.persons:
                    self.persons[person_name] = C4Person(
                        name=person_name,
                        description=""
                    )
                # Create relationship from person to this element
                self.relationships.append(C4Relationship(
                    source=person_name,
                    destination=source_c4_name,
                    description=desc,
                    technology=tech,
                    relationship_type='uses'
                ))
            return
        
        # Parse standard relationships
        parts = self._parse_relationship(value)
        if not parts:
            return
        
        target, desc, tech = parts
        
        # Determine source and destination based on annotation type
        if annotation.type == 'uses':
            source = source_c4_name
            destination = target
        elif annotation.type == 'used-by':
            source = target
            destination = source_c4_name
        elif annotation.type == 'calls':
            source = source_c4_name
            destination = target
        else:
            return
        
        relationship = C4Relationship(
            source=source,
            destination=destination,
            description=desc,
            technology=tech,
            relationship_type=annotation.type
        )
        
        self.relationships.append(relationship)
    
    def _parse_relationship(self, value: str) -> Optional[tuple]:
        """
        Parse relationship value into parts.
        
        Expected format: 'Target - "Description" - "Technology"'
        or: 'Target - "Description"'
        
        Returns:
            Tuple of (target, description, technology) or None
        """
        # Try three-part format first
        import re
        pattern = r'(.+?)\s*-\s*"([^"]+)"\s*-\s*"([^"]+)"'
        match = re.match(pattern, value)
        if match:
            target = match.group(1).strip()
            # Remove module path if present (e.g., "Name (module.path)")
            if '(' in target:
                target = target.split('(')[0].strip()
            desc = match.group(2).strip()
            tech = match.group(3).strip()
            return (target, desc, tech)
        
        # Try two-part format (for @c4-calls)
        pattern = r'(.+?)\s*-\s*"([^"]+)"'
        match = re.match(pattern, value)
        if match:
            target = match.group(1).strip()
            if '(' in target:
                target = target.split('(')[0].strip()
            desc = match.group(2).strip()
            return (target, desc, "")
        
        return None
    
    def _find_attribute(self, all_annotations: List[C4Annotation],
                        current: C4Annotation, attr_type: str) -> str:
        """
        Find an attribute annotation for a given element.
        
        Args:
            all_annotations: All annotations
            current: Current annotation we're finding attributes for
            attr_type: Type of attribute (e.g., 'technology')
            
        Returns:
            Attribute value or empty string
        """
        for annotation in all_annotations:
            if (annotation.type == attr_type and
                annotation.element_name == current.element_name and
                annotation.filepath == current.filepath):
                return annotation.value
        return ""
    
    def get_container_names(self) -> List[str]:
        """Get list of all container names."""
        return list(self.containers.keys())
    
    def get_component_names(self) -> List[str]:
        """Get list of all component names."""
        return list(self.components.keys())
    
    def validate(self) -> List[str]:
        """
        Validate the model for common issues.
        
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Check containers have required attributes
        for name, container in self.containers.items():
            if not container.technology or container.technology == "Unknown":
                errors.append(
                    f"Container '{name}' missing @c4-technology"
                )
            if not container.description:
                errors.append(
                    f"Container '{name}' missing @c4-description"
                )

        # Check components have required attributes
        for name, component in self.components.items():
            if not component.technology or component.technology == "Unknown":
                errors.append(
                    f"Component '{name}' missing @c4-technology"
                )
        
        # Check relationships point to existing elements
        all_elements = (
            set(self.containers.keys()) |
            set(self.components.keys()) |
            set(self.persons.keys()) |
            set(self.operations.keys())
        )
        
        for rel in self.relationships:
            if rel.source not in all_elements:
                errors.append(
                    f"Relationship source '{rel.source}' not found"
                )
            if rel.destination not in all_elements:
                errors.append(
                    f"Relationship destination '{rel.destination}' "
                    f"not found"
                )
        
        return errors
