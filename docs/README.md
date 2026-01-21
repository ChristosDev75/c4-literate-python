# Architecture Decision Records (ADRs)

This directory contains records of significant architectural
decisions made during the development of c4-literate-python.

## What are ADRs?

Architecture Decision Records document important design choices,
their context, alternatives considered, and consequences. They help
future contributors understand why things are the way they are.

## Index

### Core Design Decisions

- **[ADR-001: Component-to-Container Assignment Strategy](ADR-001-component-assignment.md)**
  - Status: Accepted
  - Date: 2025-01-21
  - How components are assigned to parent containers using
    filepath-based inference

## Template

When creating a new ADR, use this structure:

```markdown
# ADR-NNN: Brief Title

**Status:** Proposed | Accepted | Deprecated | Superseded  
**Date:** YYYY-MM-DD  
**Authors:** Name(s)

### Context
What is the issue we're facing? What forces are at play?

### Decision
What did we decide? State it clearly.

### Rationale
Why did we make this decision? What alternatives did we consider?

### Consequences
What are the positive and negative outcomes?

### Examples
Show concrete examples of the decision in practice.

### Future Enhancements
What might we do differently in the future?

### References
Links to relevant resources.
```

## Contributing

When making a significant architectural decision:

1. Create a new ADR file: `ADR-NNN-short-title.md`
2. Use the next available number
3. Fill in all sections
4. Update this index
5. Reference the ADR in code comments where relevant
6. Update schema/README if user-facing

## Questions?

See CONTRIBUTING.md or open a GitHub Discussion.
