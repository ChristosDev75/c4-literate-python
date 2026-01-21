# Architecture Decision Records

## ADR-001: Component-to-Container Assignment Strategy

**Status:** Accepted  
**Date:** 2025-01-21  
**Authors:** C4 Literate Python Contributors

### Context

In the C4 model hierarchy, components must exist inside containers:
```
softwareSystem
  └─ container (e.g., "API Application")
      └─ component (e.g., "Request Handler")
```

Structurizr DSL enforces this hierarchy - components cannot exist at
the same level as containers. However, our annotation schema allows
users to declare components and containers independently in different
files without explicitly linking them:

```python
# app/main.py
"""
@c4-container: API Application
"""

# app/handlers.py
"""
@c4-component: Request Handler
"""
```

**Problem:** How does the tangler know that "Request Handler"
belongs inside "API Application"?

### Decision

We assign components to containers using **filepath-based
inference**:

1. **Same File Assignment**: If a component and container are
   declared in the same Python file, the component is assigned to
   that container.

2. **Fallback Assignment**: If a component is not in the same file
   as any container, assign it to the first available container in
   alphabetical order.

3. **Orphan Handling**: If components exist but no containers are
   declared, create a default container called "Other Components"
   to hold them.

### Rationale

**Why filepath-based?**
- Simple and predictable
- Follows common code organization patterns (related code in same
  file)
- Requires no schema changes
- Works with existing annotations in notes-api

**Alternatives Considered:**

1. **Explicit annotation** - `@c4-component: Handler
   [container=API]`
   - **Rejected:** More verbose, breaks existing annotations
   - **Future:** Could add as optional enhancement

2. **Import-based inference** - Assign based on Python imports
   - **Rejected:** Complex to implement, fragile (imports change)
   - Doesn't reflect architectural intent

3. **Directory structure** - Components in `app/api/` go to
   "API" container
   - **Rejected:** Assumes specific project structure
   - Not all projects organize code this way

4. **Manual specification required** - Force users to declare
   relationships
   - **Rejected:** Too verbose, breaks literate programming flow

### Consequences

**Positive:**
- ✅ Zero-config: Works out of the box with reasonable defaults
- ✅ Predictable: Same file = same container
- ✅ Backward compatible: No schema changes needed
- ✅ Simple implementation: ~20 lines of code

**Negative:**
- ⚠️ May assign components incorrectly if code organization
     doesn't match architecture
- ⚠️ Fallback assignment is somewhat arbitrary
- ⚠️ Cannot split large containers across multiple files
     naturally

**Mitigation Strategies:**

1. **Documentation**: Clearly document the assignment strategy so
   users can organize code accordingly

2. **Validation warnings**: Warn when using fallback assignment
   (future enhancement)

3. **Manual override**: Add optional `@c4-parent-container`
   annotation in future version

### Examples

**Case 1: Same file (correct assignment)**
```python
# app/main.py
"""
@c4-container: API Application
@c4-component: FastAPI Instance
"""
# ✅ FastAPI Instance → API Application
```

**Case 2: Different files (fallback assignment)**
```python
# app/main.py
"""
@c4-container: API Application
"""

# app/models.py
"""
@c4-component: Data Validation Layer
"""
# ⚠️ Data Validation Layer → First container (API Application)
#    May or may not be correct depending on intent
```

**Case 3: Multiple containers in one file**
```python
# app/main.py
"""
@c4-container: API Application
@c4-container: Background Workers
"""
# ⚠️ Components in this file will go to first declared container
```

### Future Enhancements

**v1.0 (Future):**
- Add `@c4-parent-container: Container Name` annotation for
  explicit assignment
- Validate and warn when using fallback assignment
- Allow components to span multiple containers

**v2.0 (Future):**
- Support container archetypes from Structurizr DSL
- Smart inference using import graphs
- Multi-file container definitions

### References

- Structurizr DSL Specification:
  https://github.com/structurizr/dsl
- C4 Model: https://c4model.com/
- notes-api example codebase demonstrating this pattern

### Status

**Accepted** - Implemented in v0.9.0

**Review Date:** When we receive feedback from first 10 users
