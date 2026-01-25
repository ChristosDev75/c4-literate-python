"""
Structurizr DSL Generator

Generates Structurizr DSL from a C4 model. The DSL can be used with
Structurizr Lite or the Structurizr cloud service to render diagrams.
"""

from typing import TextIO
from .model import C4Model


class StructurizrGenerator:
    """
    Generate Structurizr DSL from a C4 model.
    
    Structurizr DSL is a text-based notation for describing software
    architecture models. This generator produces DSL that can be
    rendered into C4 diagrams.
    """
    
    def __init__(self, model: C4Model):
        self.model = model
        self.indent_level = 0
    
    def generate(self, output_file: str = "workspace.dsl"):
        """
        Generate Structurizr DSL and write to file.
        
        Args:
            output_file: Path to output DSL file
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            self._write_workspace(f)
    
    def generate_string(self) -> str:
        """
        Generate Structurizr DSL as a string.
        
        Returns:
            Complete DSL as string
        """
        lines = []
        
        # Workspace
        lines.append("workspace {")
        lines.append("")
        
        # Model
        lines.extend(self._generate_model())
        
        # Views
        lines.append("")
        lines.extend(self._generate_views())
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def _write_workspace(self, f: TextIO):
        """Write the complete workspace to file."""
        f.write("workspace {\n\n")
        
        # Model section
        for line in self._generate_model():
            f.write(line + "\n")
        
        # Views section
        f.write("\n")
        for line in self._generate_views():
            f.write(line + "\n")
        
        f.write("}\n")
    
    def _generate_model(self) -> list:
        """Generate the model section."""
        lines = []
        lines.append("    model {")
        lines.append("")
        
        # Generate persons
        for person in self.model.persons.values():
            lines.append(f'        {self._safe_id(person.name)} = '
                        f'person "{person.name}"')
        
        if self.model.persons:
            lines.append("")
        
        # Create a software system to contain everything
        # (required by Structurizr DSL)
        if self.model.containers or self.model.components:
            lines.append('        system = softwareSystem "Software System" {')
            lines.append("")
            
            # Group components by their parent container
            components_by_container = {}
            for comp_name, component in self.model.components.items():
                parent = component.parent_container_name
                if parent not in components_by_container:
                    components_by_container[parent] = []
                components_by_container[parent].append(component)
            
            # Generate containers with their components nested inside
            for container in self.model.containers.values():
                lines.append(
                    f'            {self._safe_id(container.name)} = '
                    f'container "{container.name}" {{'
                )
                lines.append(
                    f'                technology "{container.technology}"'
                )
                if container.description:
                    lines.append(
                        f'                description "{container.description}"'
                    )
                
                # Add components that belong to this container
                if container.name in components_by_container:
                    lines.append("")
                    for component in components_by_container[container.name]:
                        lines.append(
                            f'                {self._safe_id(component.name)} = '
                            f'component "{component.name}" {{'
                        )
                        lines.append(
                            f'                    technology '
                            f'"{component.technology}"'
                        )
                        if component.description:
                            lines.append(
                                f'                    description '
                                f'"{component.description}"'
                            )
                        lines.append('                }')
                
                lines.append('            }')
                lines.append("")
            
            # Handle orphan components (no parent container)
            orphan_components = components_by_container.get(None, [])
            if orphan_components:
                lines.append(
                    '            # Orphan components (no parent container)'
                )
                lines.append(
                    '            defaultContainer = container '
                    '"Other Components" {'
                )
                lines.append('                technology "Python"')
                
                for component in orphan_components:
                    lines.append("")
                    lines.append(
                        f'                {self._safe_id(component.name)} = '
                        f'component "{component.name}" {{'
                    )
                    lines.append(
                        f'                    technology '
                        f'"{component.technology}"'
                    )
                    if component.description:
                        lines.append(
                            f'                    description '
                            f'"{component.description}"'
                        )
                    lines.append('                }')
                
                lines.append('            }')
                lines.append("")
            
            lines.append('        }')
            lines.append("")
        
        # Generate relationships
        if self.model.relationships:
            lines.append("        # Relationships")
            for rel in self.model.relationships:
                # Resolve operations to their parent containers
                source = self._resolve_element(rel.source)
                dest = self._resolve_element(rel.destination)

                source_id = self._safe_id(source)
                dest_id = self._safe_id(dest)
                desc = rel.description

                if rel.technology:
                    lines.append(
                        f'        {source_id} -> {dest_id} '
                        f'"{desc}" "{rel.technology}"'
                    )
                else:
                    lines.append(
                        f'        {source_id} -> {dest_id} "{desc}"'
                    )
            lines.append("")
        
        lines.append("    }")
        
        return lines
    
    def _generate_views(self) -> list:
        """Generate the views section."""
        lines = []
        lines.append("    views {")
        lines.append("")
        
        # System context view (if we have a system)
        if self.model.containers or self.model.components:
            lines.append('        systemContext system "SystemContext" {')
            lines.append('            include *')
            lines.append('            autoLayout')
            lines.append('        }')
            lines.append("")
        
        # Container view
        if self.model.containers:
            lines.append('        container system "Containers" {')
            lines.append('            include *')
            lines.append('            autoLayout')
            lines.append('        }')
            lines.append("")
        
        # Component views (one per container that has components)
        if self.model.components:
            # Find containers that have components
            containers_with_components = set()
            for component in self.model.components.values():
                if component.parent_container_name:
                    containers_with_components.add(component.parent_container_name)

            # Generate a component view for each container
            for container_name in containers_with_components:
                container_id = self._safe_id(container_name)
                view_name = f"{container_id}Components"
                lines.append(f'        component {container_id} "{view_name}" {{')
                lines.append('            include *')
                lines.append('            autoLayout')
                lines.append('        }')
                lines.append("")
        
        # Styles
        lines.append("        styles {")
        lines.append('            element "Person" {')
        lines.append('                shape person')
        lines.append('            }')
        lines.append('            element "Software System" {')
        lines.append('                background #1168bd')
        lines.append('                color #ffffff')
        lines.append('            }')
        lines.append('            element "Container" {')
        lines.append('                background #438dd5')
        lines.append('                color #ffffff')
        lines.append('            }')
        lines.append('            element "Component" {')
        lines.append('                background #85bbf0')
        lines.append('                color #000000')
        lines.append('            }')
        lines.append('        }')
        
        lines.append("    }")
        
        return lines
    
    def _resolve_element(self, element_name: str) -> str:
        """
        Resolve an element name to its parent if it's an operation.

        Operations are not separate elements in Structurizr DSL - they're
        just relationships from their parent container/component. This
        method resolves operation names to their parent elements.

        Args:
            element_name: Name of element (could be operation, container, etc.)

        Returns:
            Resolved element name (container/component if operation, otherwise same)
        """
        # Check if this is an operation
        if element_name in self.model.operations:
            operation = self.model.operations[element_name]
            # Return the parent container if it exists
            if operation.parent_container_name:
                return operation.parent_container_name

        # Otherwise return as-is
        return element_name

    def _safe_id(self, name: str) -> str:
        """
        Convert a name to a safe identifier for Structurizr DSL.

        Args:
            name: Element name

        Returns:
            Safe identifier (camelCase, no spaces or special chars)
        """
        # Remove special characters and convert to camelCase
        words = name.replace('-', ' ').replace('_', ' ').split()
        if not words:
            return "element"

        # First word lowercase, rest capitalized
        safe = words[0].lower()
        for word in words[1:]:
            safe += word.capitalize()

        # Remove any remaining special characters
        safe = ''.join(c for c in safe if c.isalnum())

        return safe or "element"
