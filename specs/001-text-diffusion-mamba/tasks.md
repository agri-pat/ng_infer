# Tasks: Text Diffusion Mamba API Server

**Input**: Design documents from `/specs/001-text-diffusion-mamba/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Test tasks included based on constitution requirements (80% coverage, TDD approach)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths shown below follow single project structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project directory structure (src/, tests/, scripts/, models/) per implementation plan
- [ ] T002 Create requirements.txt with dependencies: FastAPI, Uvicorn, PyTorch, mamba-ssm, pydantic, python-dotenv
- [ ] T003 [P] Create pytest configuration file (pyproject.toml with pytest settings)
- [ ] T004 [P] Create .env.example file with environment variables (MODEL_PATH, CUDA_DEVICE, DIFFUSION_STEPS)
- [ ] T005 [P] Create README.md with project overview and quickstart

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Create src/__init__.py with package initialization
- [ ] T007 Create src/config.py with Config class for model paths, GPU settings, diffusion parameters
- [ ] T008 [P] Implement Configuration validation in src/config.py (check MODEL_PATH exists, CUDA_DEVICE valid)
- [ ] T009 Create error handling utilities in src/config.py (custom exceptions for validation errors)
- [ ] T010 [P] Create src/__init__.py with module-level constants and imports
- [ ] T011 [P] Create src/schemas.py with Pydantic base models (Message, ChatCompletionRequest, ChatCompletionResponse)
- [ ] T012 Implement ChatCompletionRequest validation in src/schemas.py (roles, ranges, non-empty messages)
- [ ] T013 [P] Implement ChatCompletionResponse validation in src/schemas.py (valid finish_reason, non-empty content)
- [ ] T014 [P] Implement TokenUsage model in src/schemas.py for statistics tracking

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Generate Text Completion via API (Priority: P1) 🎯 MVP

**Goal**: Implement OpenAI-compatible `/v1/chat/completions` endpoint that accepts conversation messages and returns generated text via parallel diffusion

**Independent Test**: Send POST request to endpoint with sample prompt and verify JSON response with generated text using curl

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T015 [P] [US1] Create contract test for OpenAI API endpoint in tests/contract/test_api.py (validate request/response format)
- [ ] T016 [P] [US1] Create integration test for generation flow in tests/integration/test_diffusion.py (full end-to-end test)
- [ ] T017 [US1] Write unit test for ChatCompletionRequest validation in tests/unit/test_schemas.py
- [ ] T018 [US1] Write unit test for ChatCompletionResponse schema in tests/unit/test_schemas.py

### Implementation for User Story 1

- [ ] T019 [US1] Create src/engine.py with DiffuMambaEngine class skeleton
- [ ] T020 [US1] Implement Model and Tokenizer loading in src/engine.py (async initialize method)
- [ ] T021 [US1] Add GPU device configuration in src/engine.py (CUDA device mapping for ROCm)
- [ ] T022 [US1] Implement DiffuMamba2Model initialization in src/engine.py (use mamba_ssm library)
- [ ] T023 [US1] Implement float16 precision configuration in src/engine.py (torch.float16 for VRAM optimization)
- [ ] T024 [US1] Implement session context management in src/engine.py (SessionContext class for multi-turn conversations)
- [ ] T025 [US1] Implement prompt parsing in src/engine.py (convert messages array to single string)
- [ ] T026 [US1] Implement noise tensor initialization in src/engine.py (Gaussian noise, shape [1, sequence_length])
- [ ] T027 [US1] Implement reverse diffusion loop in src/engine.py (50 steps, timestep iteration)
- [ ] T028 [US1] Integrate Mamba-2 selective scan kernels in reverse diffusion loop
- [ ] T029 [US1] Implement text decoding from tensor to string in src/engine.py (using tokenizer)
- [ ] T030 [US1] Implement TokenUsage calculation in src/engine.py (estimate token counts)
- [ ] T031 [US1] Add error handling for generation failures in src/engine.py (clear error messages)
- [ ] T032 [US1] Implement ChatCompletionResponse formatting in src/engine.py (assemble response structure)
- [ ] T033 [US1] Create src/main.py with FastAPI application skeleton
- [ ] T034 [US1] Implement /v1/chat/completions POST endpoint in src/main.py (route handler)
- [ ] T035 [US1] Add request validation in endpoint (Pydantic model validation)
- [ ] T036 [US1] Add response formatting in endpoint (return ChatCompletionResponse)
- [ ] T037 [US1] Add usage statistics tracking in endpoint
- [ ] T038 [US1] Implement error response formatting for validation errors (400 status codes)
- [ ] T039 [US1] Add logging for request/response in src/main.py (request logging, generation timing)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - System Initialization and Resource Management (Priority: P2)

**Goal**: Implement FastAPI lifespan events to load model on startup and release GPU resources on shutdown

**Independent Test**: Start server and verify model loads before accepting requests; terminate server and confirm GPU memory cleared

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T040 [P] [US2] Create unit test for DiffuMambaEngine initialization in tests/unit/test_engine.py
- [ ] T041 [P] [US2] Create unit test for DiffuMambaEngine cleanup in tests/unit/test_engine.py
- [ ] T042 [US2] Create integration test for server lifecycle in tests/integration/test_server_lifecycle.py

### Implementation for User Story 2

- [ ] T043 [US2] Implement FastAPI lifespan context manager in src/main.py (startup/shutdown events)
- [ ] T044 [US2] Add model loading to startup event in src/main.py (wait for initialization to complete)
- [ ] T045 [US2] Add token loading to startup event in src/main.py (ensure model ready before accepting requests)
- [ ] T046 [US2] Implement model cleanup to shutdown event in src/main.py (delete model and tokenizer)
- [ ] T047 [US2] Add CUDA cache clearing in shutdown event in src/main.py (torch.cuda.empty_cache())
- [ ] T048 [US2] Add status tracking in DiffuMambaEngine in src/engine.py (idle, loading, ready, error states)
- [ ] T049 [US2] Add status change logging in DiffuMambaEngine in src/engine.py (log state transitions)
- [ ] T050 [US2] Add concurrent request handling tests in src/engine.py (verify multiple requests don't exhaust memory)
- [ ] T051 [US2] Implement graceful shutdown handling in src/main.py (wait for in-flight requests to complete)
- [ ] T052 [US2] Add health check endpoint in src/main.py (optional: /health endpoint to check model status)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T053 [P] Add comprehensive docstrings to src/engine.py (DiffuMambaEngine class and methods)
- [ ] T054 [P] Add comprehensive docstrings to src/schemas.py (all Pydantic models)
- [ ] T055 [P] Add comprehensive docstrings to src/config.py (Config class and validation rules)
- [ ] T056 [P] Add comprehensive docstrings to src/main.py (FastAPI app and endpoints)
- [ ] T057 Add code comments for complex diffusion logic in src/engine.py
- [ ] T058 Add code comments for CUDA operations in src/engine.py
- [ ] T059 [P] Add type hints to all functions in src/engine.py
- [ ] T060 [P] Add type hints to all functions in src/schemas.py
- [ ] T061 [P] Add type hints to all functions in src/config.py
- [ ] T062 [P] Add type hints to all functions in src/main.py
- [ ] T063 Run ruff lint check on src/ directory and fix issues
- [ ] T064 Run pytest with coverage reporting (target 80% coverage for engine and schemas)
- [ ] T065 Run pytest with strict type checking and fix type errors
- [ ] T066 Update quickstart.md with actual usage examples and troubleshooting
- [ ] T067 Verify API contract compliance with OpenAI format (test with OpenAI SDK if available)
- [ ] T068 Performance test: measure generation time for 1000 token request (target <30s)
- [ ] T069 Performance test: verify memory usage stays <512MB per process under load
- [ ] T070 Validate constitution compliance: all tests passing, code quality standards met
- [ ] T071 Update AGENTS.md with project technologies (already updated by plan phase, verify)
- [ ] T072 Final smoke test: start server and verify endpoint responds to valid request

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on Foundational phase completion
- **Polish (Phase 5)**: Depends on both User Story 1 and User Story 2 being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of User Story 1, but uses same infrastructure
  - US2 can proceed in parallel with US1 after Foundational phase
  - US2 enhances US1 with lifecycle management (startup/shutdown)

### Within Each User Story

**User Story 1 (API Generation)**:
- Tests (T015-T018) MUST be written and FAIL before implementation (T019-T039)
- T019 (Engine skeleton) → T020 (Model loading) → T026 (Noise initialization) → T027-T028 (Diffusion loop)
- T029 (Decoding) → T033 (FastAPI app) → T034 (Endpoint) → T035-T039 (Integration and logging)

**User Story 2 (Resource Management)**:
- Tests (T040-T042) MUST be written and FAIL before implementation (T043-T052)
- T043 (Lifespan) → T044-T045 (Startup loading) → T046-T047 (Shutdown cleanup) → T048-T050 (Status tracking)
- T051 (Concurrency tests) → T052 (Health check)

### Parallel Opportunities

- **Phase 1**: T003, T004, T005 can run in parallel (configure tools, env, docs)
- **Phase 2**: T006, T010 (different files), T011, T013, T014 can run in parallel
  - T012 must wait for T011 (schema validation depends on schema creation)
- **User Story 1 Tests**: T015 and T016 can run in parallel
  - T017 and T018 depend on T011-T013 being complete
- **User Story 2 Tests**: T040 and T041 can run in parallel
- **Documentation**: T053, T054, T055, T056, T059, T060, T061, T062 can run in parallel
- **Code Comments**: T057 and T058 are parallelizable
- **Type Hints**: T059, T060, T061, T062 can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Create contract test for OpenAI API endpoint in tests/contract/test_api.py"
Task: "Create integration test for generation flow in tests/integration/test_diffusion.py"
Task: "Write unit test for ChatCompletionRequest validation in tests/unit/test_schemas.py"
Task: "Write unit test for ChatCompletionResponse schema in tests/unit/test_schemas.py"

# Launch parallel implementation tasks:
Task: "Implement Model and Tokenizer loading in src/engine.py"
Task: "Implement ChatCompletionRequest validation in src/schemas.py"
Task: "Implement ChatCompletionResponse validation in src/schemas.py"
Task: "Implement TokenUsage model in src/schemas.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently with curl
   - Send test request to /v1/chat/completions endpoint
   - Verify JSON response format matches OpenAI API
   - Confirm generation completes and returns text
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
   - Users can now integrate the API for text generation
3. Add User Story 2 → Test independently → Deploy/Demo
   - Production deployments benefit from proper lifecycle management
   - GPU resources managed cleanly during server restart
4. Polish → Final validation, performance testing, documentation
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T014)
2. Once Foundational is done:
   - Developer A: User Story 1 implementation (T019-T039) and tests (T015-T018)
   - Developer B: User Story 2 implementation (T043-T052) and tests (T040-T042)
3. Review combined changes, merge US1 and US2
4. Developer C: Polish tasks (T053-T072)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability (US1, US2)
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Constitution compliance: 80% test coverage, TDD approach, code quality standards

---

## Task Summary

**Total Tasks**: 72
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 9 tasks
- Phase 3 (User Story 1): 25 tasks (19 implementation + 6 tests)
- Phase 4 (User Story 2): 14 tasks (10 implementation + 4 tests)
- Phase 5 (Polish): 20 tasks

**Parallel Opportunities**: 25 tasks marked [P] can run in parallel (35% of total)

**User Story Breakdown**:
- User Story 1 (P1): 25 tasks
- User Story 2 (P2): 14 tasks

**Suggested MVP Scope**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only) = 39 tasks
- Delivers fully functional text generation API
- Can be independently tested and deployed
- Provides immediate value for downstream applications

**Independent Test Criteria**:
- User Story 1: Send POST to /v1/chat/completions with sample prompt, receive JSON with generated text
- User Story 2: Start server, verify model loaded, terminate server, check GPU memory cleared
- Polish: All tests passing, 80% coverage, no linting errors, performance targets met
