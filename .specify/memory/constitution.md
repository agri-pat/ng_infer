<!--
SYNC IMPACT REPORT
==================
Version change: 0.0.0 → 1.0.0
Rationale: Initial constitution ratification with four core principles (Code Quality, Testing Standards, User Experience Consistency, Performance Requirements)

Modified principles: N/A (initial version)
Added sections: Core Principles (Code Quality, Testing Standards, User Experience Consistency, Performance Requirements), Code Quality Standards, Testing Standards, User Experience Standards, Performance Standards, Development Workflow

Removed sections: N/A

Templates requiring updates:
✅ plan-template.md - Constitution Check section aligns with new principles
✅ spec-template.md - Requirements align with UX standards and testing standards
✅ tasks-template.md - Task organization supports quality, testing, UX, and performance

Follow-up TODOs: None
-->

# ng_infer Constitution

## Core Principles

### I. Code Quality

MUST maintain high code quality through:
- **Readability**: Clear, self-documenting code with meaningful naming conventions
- **Maintainability**: Follow established patterns, minimize complexity, enable easy modification
- **Reusability**: Design components for reuse, avoid duplication
- **Documentation**: Essential code comments explain WHY, not WHAT is visible in code

**Rationale**: High-quality code reduces technical debt, accelerates onboarding, and enables confident refactoring over time.

### II. Testing Standards

MUST follow test-driven development practices:
- **Test-First**: Write failing tests before implementation (RED-GREEN-REFACTOR cycle)
- **Test Coverage**: Maintain minimum coverage thresholds for critical paths
- **Test Independence**: Tests must be isolated and not depend on each other
- **Test Clarity**: Test names must describe the behavior being verified

**Rationale**: Comprehensive testing catches regressions early, enables confident refactoring, and serves as living documentation.

### III. User Experience Consistency

MUST maintain consistent user experience across features:
- **Predictable Patterns**: Follow established UI/UX patterns for similar functionality
- **Accessibility**: Ensure all features meet WCAG AA standards
- **Feedback**: Provide clear, immediate feedback for all user actions
- **Error Handling**: Graceful error messages with actionable next steps

**Rationale**: Consistent UX reduces cognitive load, builds user trust, and makes features learnable.

### IV. Performance Requirements

MUST meet performance standards:
- **Measurable Goals**: Define specific performance targets for each feature
- **Responsive Design**: Ensure UI remains fluid and responsive under load
- **Resource Efficiency**: Minimize memory usage and unnecessary computation
- **Scalability**: Design for expected growth in users/data

**Rationale**: Performance directly impacts user satisfaction, system reliability, and operational costs.

## Code Quality Standards

### Readability Rules

- Variable and function names MUST clearly indicate purpose and type
- Complex logic MUST be broken into smaller, well-named functions
- Maximum function length: 50 lines (excluding comments and documentation)
- Maximum cyclomatic complexity: 10 per function
- Comments MUST explain business logic and non-obvious decisions

### Maintainability Rules

- NO global state that can cause side effects
- Functions MUST have a single responsibility (Single Responsibility Principle)
- NO code duplication (DRY - Don't Repeat Yourself)
- Constants MUST be defined at module or class level
- Side effects MUST be explicit and documented

### Reusability Rules

- Components MUST be designed as generic modules, not project-specific
- Configuration MUST be externalized (environment variables, config files)
- Public APIs MUST include type hints and documentation
- Shared utilities MUST be in dedicated utility modules

## Testing Standards

### Coverage Requirements

- Unit tests: Minimum 80% coverage for business logic
- Integration tests: Required for API contracts, database interactions
- E2E tests: Required for critical user journeys

### Test Structure

- Tests MUST be co-located with source code or in parallel structure
- Test files MUST be named `test_<module>.py` or `*_test.py`
- Test classes MUST be named `Test<Feature>`
- Test methods MUST be named `test_<scenario>`
- Assertions MUST use descriptive parameter names

### Test Writing Rules

- Tests MUST be deterministic (same input = same output every time)
- Tests MUST mock external dependencies (API calls, databases)
- Tests MUST run in isolation (no shared state between tests)
- Setup/teardown MUST be efficient and fast

## User Experience Standards

### Consistency Rules

- UI patterns MUST follow established design system (if any)
- Color, typography, and spacing MUST follow established guidelines
- Navigation MUST follow consistent patterns
- Naming conventions MUST be uniform across features

### Accessibility Rules

- All interactive elements MUST be keyboard accessible
- Color contrast ratio MUST meet WCAG AA (4.5:1 for normal text)
- Text MUST not rely solely on color for information
- All images MUST have alt text
- Forms MUST have proper labels and error messages

### Feedback Rules

- Loading states MUST be visible during async operations
- Success/error messages MUST appear near the action
- Progress indicators MUST show elapsed time or percentage
- Long operations MUST support cancellation

## Performance Standards

### Responsiveness Targets

- Critical paths MUST complete in under 200ms (95th percentile)
- UI rendering MUST not block for more than 50ms per frame
- Page load: Maximum 2 seconds (LCP)
- Time to Interactive: Maximum 3 seconds (TTI)

### Resource Limits

- Memory usage: Maximum 512MB per process under normal load
- Disk I/O: Avoid unnecessary write operations
- Network requests: MUST implement caching for repeated calls
- Image optimization: Maximum 100KB per image for web

### Scalability Requirements

- System MUST handle 1000 concurrent users without degradation
- Database queries MUST be optimized (avoid N+1 queries)
- API response time: Maximum 500ms p95 for authenticated requests
- Cache invalidation: No stale data older than 5 minutes

## Development Workflow

### Code Review Requirements

- ALL changes MUST pass automated tests (typecheck, linters, tests)
- Code reviews MUST verify compliance with all four principles
- At least one reviewer MUST approve changes (lead approver preferred)
- Comments MUST address rationale, not just style

### Quality Gates

- Merge block: All tests MUST pass with 100% success rate
- PR description MUST explain the change and its impact
- Documentation MUST be updated for public API changes
- Performance benchmarks MUST pass for affected features

### Version Control

- Commits MUST be atomic and focused (one logical change per commit)
- Commit messages MUST describe WHAT and WHY (conventional commits)
- Branch naming MUST follow `feature/`, `fix/`, `refactor/` prefixes
- CI/CD pipeline MUST validate all code before merge

## Governance

**Constitution Authority**: This constitution supersedes all other development practices. In case of conflicts, constitutional rules take precedence.

**Amendment Process**:
1. Draft amendment proposal with rationale
2. Document impact on existing principles and templates
3. Review by project maintainers
4. Version bump per semantic versioning rules
5. Update all dependent templates and documentation

**Compliance Review**:
- PRs MUST be checked for constitutional compliance
- Code reviews MUST include quality, testing, UX, and performance criteria
- Technical debt exceeding 10% MUST be justified and tracked
- Regular audits (quarterly) ensure ongoing compliance

**Versioning Policy**:
- MAJOR: Backward-incompatible governance changes or principle removals
- MINOR: New principles or sections added or materially expanded
- PATCH: Clarifications, wording improvements, non-semantic refinements

**Compliance Escalation**:
- Minor violations: Fixed during code review
- Significant violations: Block merge until resolved
- Repeated violations: Updated training and documentation required

**Version**: 1.0.0 | **Ratified**: 2026-04-16 | **Last Amended**: 2026-04-16
