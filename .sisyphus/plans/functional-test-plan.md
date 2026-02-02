# AI Ops Platform - 完整功能测试规划

## TL;DR

> **Quick Summary**: 为Django + React全栈应用构建完整的测试体系,包括后端pytest扩展、前端Playwright E2E、API性能测试和GitHub Actions CI/CD集成。
>
> **Deliverables**:
> - 后端测试: 24个API端点的单元+集成测试,80%覆盖率
> - 前端E2E: 6个页面的关键用户流程测试
> - 性能测试: API响应时间基准测试 + 10并发用户负载测试
> - CI/CD: GitHub Actions工作流,自动运行所有测试
> - 测试数据: pytest fixtures + factory_boy数据生成
>
> **Estimated Effort**: Large (50-60个TODO)
> **Parallel Execution**: YES - 3 waves
> **Critical Path**: Fixtures Setup → Backend Tests → E2E Tests → CI/CD Integration

---

## Context

### Original Request
为AI Ops Platform项目制定一个完整的功能测试规划,要求:
1. 覆盖完整功能测试(单元测试 + 集成测试 + E2E测试)
2. 高度自动化(CI/CD集成,每次提交自动运行)
3. 包含基本性能测试(API响应时间和并发测试)

### Interview Summary
**Key Discussions**:
- 测试框架偏好: 后端pytest(已有基础) + 前端Playwright E2E
- CI/CD平台: GitHub Actions
- 测试数据策略: 使用pytest fixtures + factory_boy
- 性能测试需求: 基本性能测试(非高级负载测试)

**Applied Defaults (based on Metis analysis)**:
- 覆盖率目标: 80%行覆盖率
- 性能基准: GET <200ms, POST <500ms
- 并发目标: 10个并发用户,每个100个请求
- 浏览器矩阵: Chrome(headless for CI)
- E2E粒度: 每页1条happy path测试(6页=6条测试)
- 执行时间目标: 全部测试<10分钟

### Metis Review

**Identified Gaps (addressed)**:

**Guardrails Applied**:
- **MUST NOT**: 创建fixtures超过4个实体(Alert/Webhook/AIAnalysis/Integration)
- **MUST NOT**: 每页超过1条E2E测试(总共6条)
- **MUST NOT**: 创建前端单元测试(仅E2E测试)
- **MUST NOT**: 实现高级负载测试(仅基本pytest-benchmark + Locust冒烟测试)
- **PATTERN**: 遵循现有的backend/test_normalizer.py结构

**Scope Boundaries**:
- **INCLUDE**: 后端24个端点的测试
- **INCLUDE**: 前端6个页面的E2E测试
- **INCLUDE**: 基本API性能基准测试
- **EXCLUDE**: 安全测试、可访问性测试、前端单元测试
- **EXCLUDE**: 高级负载测试(stress/soak/spike testing)

**Auto-Resolved Decisions**:
- 测试数据库: Django测试数据库(事务隔离)
- 外部服务mock: unittest.mock在API边界
- 并行化: pytest-xdist(后端) + Playwright workers(E2E)
- Flaky测试策略: 失败重试1次
- 认证测试: DEBUG模式使用AllowAny,生产环境使用IsAuthenticated

---

## Work Objectives

### Core Objective
构建完整的测试基础设施,确保所有核心功能有自动化测试覆盖,并通过CI/CD自动执行。

### Concrete Deliverables
- **Backend**: 24个API端点的单元+集成测试文件
- **Frontend**: 6个Playwright E2E测试文件
- **Performance**: pytest-benchmark配置 + Locust负载测试脚本
- **Fixtures**: 4个核心实体的pytest fixtures
- **CI/CD**: GitHub Actions工作流配置
- **Documentation**: 测试运行指南

### Definition of Done
- [ ] `pytest backend/` → 全部通过,覆盖率≥80%
- [ ] `npm run test:e2e` → 全部6条E2E测试通过
- [ ] `pytest backend/tests/performance/` → 性能基准测试通过,响应时间<200ms
- [ ] `locust -f backend/tests/performance/load_test.py` → 10并发用户测试通过,无错误
- [ ] GitHub Actions workflow运行成功,所有测试通过
- [ ] README.md包含测试运行说明

### Must Have
- 后端所有24个API端点至少1个测试用例
- 前端6个页面每个至少1条happy path E2E测试
- pytest fixtures覆盖Alert/Webhook/AIAnalysis/Integration 4个实体
- GitHub Actions workflow在每次push/PR时自动运行所有测试
- 性能测试覆盖主要API端点,建立性能基准

### Must NOT Have (Guardrails)
- **NO** 前端单元测试(仅E2E)
- **NO** 超过4个实体的fixtures(Alert/Webhook/AIAnalysis/Integration)
- **NO** 高级负载测试(仅基本并发测试)
- **NO** E2E测试的negative path(这些属于单元/集成测试)
- **NO** 每页超过1条E2E测试
- **NO** 测试私有方法或实现细节(仅测试公共API)

---

## Verification Strategy

### Test Decision
- **Infrastructure exists**: YES (backend已有pytest,frontend无测试)
- **User wants tests**: TDD approach for new tests, extend existing tests
- **Framework**: pytest (backend) + Playwright (frontend E2E) + pytest-benchmark (performance)

### TDD Workflow

Each TODO follows RED-GREEN-REFACTOR:

**Task Structure**:
1. **RED**: Write failing test first
   - Test file: `backend/{module}/tests/test_{feature}.py`
   - Test command: `pytest backend/{module}/tests/test_{feature}.py -v`
   - Expected: FAIL (test exists, may pass or fail)
2. **GREEN**: Ensure test passes (or implements missing functionality)
   - Command: `pytest backend/{module}/tests/test_{feature}.py -v`
   - Expected: PASS
3. **REFACTOR**: Clean up while keeping green
   - Command: `pytest backend/{module}/tests/test_{feature}.py -v`
   - Expected: PASS

### Test Setup Tasks (if infrastructure doesn't exist)

- [ ] 0.1 Setup Backend Test Infrastructure
  - Install: `pip install pytest pytest-django pytest-cov pytest-xdist pytest-benchmark factory-boy`
  - Config: Create `backend/pytest.ini`
  - Verify: `pytest --help` → shows pytest help
  - Example: Verify `python -m pytest backend/alerts/tests/test_normalizer.py::TestAlertSeverity::test_from_string_critical` → PASS

- [ ] 0.2 Setup Frontend E2E Test Infrastructure
  - Install: `npm install -D @playwright/test`
  - Config: Create `frontend/playwright.config.ts`
  - Verify: `npx playwright test --help` → shows Playwright help
  - Install browsers: `npx playwright install chromium`
  - Example: Create test file, verify `npx playwright test` → detects test

- [ ] 0.3 Setup Performance Test Infrastructure
  - Install: `pip install pytest-benchmark locust`
  - Config: Create `backend/tests/performance/` directory
  - Verify: `pytest-benchmark --help` → shows pytest-benchmark help
  - Verify: `locust --help` → shows Locust help

### Automated Verification (ALWAYS include, choose by deliverable type)

**For Backend API changes** (using Bash curl):
```bash
# Agent runs:
cd backend && pytest tests/alerts/test_views.py -v --cov=alerts --cov-report=term-missing
# Assert: Coverage >= 80%
# Assert: All tests pass
```

**For Frontend E2E changes** (using Playwright):
```bash
# Agent runs via Playwright automation:
cd frontend && npx playwright test --headed=false --project=chromium
# Assert: All tests pass (0 failures)
# Screenshots saved: playwright-report/*.png on failure
```

**For Performance tests** (using Bash):
```bash
# Agent runs:
cd backend && pytest tests/performance/test_api_benchmark.py --benchmark-only
# Assert: Median response time < 200ms for GET, < 500ms for POST
```

**For Load tests** (using Bash):
```bash
# Agent runs:
cd backend && locust -f tests/performance/load_test.py --headless -u 10 -r 10 -t 1m
# Assert: No failures, 95%+ success rate
```

**Evidence to Capture**:
- [ ] pytest coverage report output
- [ ] Playwright test results (screenshot on failure)
- [ ] Performance benchmark results (JSON)
- [ ] Locust load test statistics

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Start Immediately):
├── Task 1: Setup Backend Test Infrastructure (pytest fixtures, config)
├── Task 2: Setup Frontend E2E Infrastructure (Playwright config)
└── Task 3: Setup Performance Test Infrastructure (pytest-benchmark, Locust)

Wave 2 (After Wave 1):
├── Task 4-10: Backend Unit Tests (7 modules parallel)
├── Task 11-14: Backend Integration Tests (4 API groups parallel)
└── Task 15-20: Frontend E2E Tests (6 pages parallel)

Wave 3 (After Wave 2):
├── Task 21: Backend Performance Tests
├── Task 22: Load Tests
└── Task 23: GitHub Actions Workflow

Critical Path: Task 1 → Task 4 → Task 21 → Task 23
Parallel Speedup: ~50% faster than sequential
```

### Dependency Matrix

| Task | Depends On | Blocks | Can Parallelize With |
|------|------------|--------|---------------------|
| 1 | None | 4-10, 11-14 | 2, 3 |
| 2 | None | 15-20 | 1, 3 |
| 3 | None | 21, 22 | 1, 2 |
| 4-10 | 1 | 11-14 | Each other, 15-20 |
| 11-14 | 4-10 | 21, 22 | 15-20 |
| 15-20 | 2 | None (independent) | 4-14 |
| 21 | 4-10, 11-14 | 22 | None |
| 22 | 3, 21 | 23 | None |
| 23 | 21, 22 | None | None (final) |

### Agent Dispatch Summary

| Wave | Tasks | Recommended Agents |
|------|-------|-------------------|
| 1 | 1, 2, 3 | delegate_task(category="quick", load_skills=[], run_in_background=true) |
| 2 | 4-14 | delegate_task(category="unspecified-high", load_skills=[], run_in_background=true) |
| 2 | 15-20 | delegate_task(category="quick", load_skills=["playwright"], run_in_background=true) |
| 3 | 21-23 | delegate_task(category="unspecified-high", load_skills=[], run_in_background=true) |

---

## TODOs

- [ ] 0.1 Setup Backend Test Infrastructure

  **What to do**:
  - Install pytest and dependencies: `pip install pytest pytest-django pytest-cov pytest-xdist pytest-benchmark factory-boy`
  - Create `backend/pytest.ini` with Django test settings
  - Create `backend/conftest.py` with global fixtures
  - Verify pytest setup works with existing tests

  **Must NOT do**:
  - NO: Install other testing frameworks (Jest, Mocha, etc.)
  - NO: Change existing test structure in backend/alerts/tests/

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Simple infrastructure setup, well-defined patterns
  - **Skills**: `[]`
    - No specialized skills needed - standard package installation

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 0.2, 0.3)
  - **Blocks**: Tasks 1-10 (backend tests)
  - **Blocked By**: None (can start immediately)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/alerts/tests/test_normalizer.py:1-50` - Existing pytest test structure
  - `backend/pytest.ini` (doesn't exist yet, but follow pytest-django patterns)

  **API/Type References** (contracts to implement against):
  - `backend/ops_platform/settings.py` - Django settings for test database
  - `backend/alerts/models.py:Alert` - Alert model structure for fixtures

  **Test References** (testing patterns to follow):
  - `backend/alerts/tests/test_normalizer.py:TestAlertSeverity` - Test class structure
  - `backend/ai_analysis/tests/test_ai_analysis.py` - AI test patterns

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Project overview for context

  **External References** (libraries and frameworks):
  - Official docs: https://pytest-django.readthedocs.io/ - pytest-django configuration
  - Official docs: https://factoryboy.readthedocs.io/ - factory_boy usage

  **WHY Each Reference Matters**:
  - Existing test structure ensures consistency with project conventions
  - Django settings needed for pytest-django database configuration
  - Alert model needed to create meaningful fixtures

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] pytest.ini created in backend/
  - [ ] conftest.py created with Django pytest configuration
  - [ ] pytest backend/alerts/tests/test_normalizer.py → PASS (3+ tests)
  - [ ] pytest --help shows pytest-django is loaded
  - [ ] pytest --cov works (coverage plugin installed)

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Infrastructure Setup** (using Bash):
  ```bash
  # Agent runs:
  cd backend && python -m pytest --help | grep pytest-django
  # Assert: Output contains "pytest-django"

  cd backend && python -m pytest alerts/tests/test_normalizer.py::TestAlertSeverity::test_from_string_critical -v
  # Assert: Test passes (PASSED)

  cd backend && python -m pytest --version
  # Assert: pytest version displayed

  pip list | grep pytest
  # Assert: pytest, pytest-django, pytest-cov, pytest-xdist, pytest-benchmark, factory-boy all listed
  ```

  **Evidence to Capture**:
  - [ ] pytest --help output showing pytest-django plugin
  - [ ] Successful test run output
  - [ ] pip list showing all installed packages

  **Commit**: NO (group with Task 0.2 and 0.3)
  - Message: `feat(test): setup backend test infrastructure`
  - Files: backend/pytest.ini, backend/conftest.py, backend/requirements.txt
  - Pre-commit: `pytest backend/alerts/tests/ -v`

---

- [ ] 0.2 Setup Frontend E2E Test Infrastructure

  **What to do**:
  - Install Playwright: `npm install -D @playwright/test`
  - Create `frontend/playwright.config.ts` with project configuration
  - Install Chromium browser: `npx playwright install chromium`
  - Create example test file `frontend/e2e/example.spec.ts`
  - Add test scripts to package.json (test:e2e, test:e2e:ui)
  - Configure .gitignore for playwright-report/

  **Must NOT do**:
  - NO: Install unit testing frameworks (Jest, Vitest)
  - NO: Setup component testing (only E2E page testing)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Standard Playwright setup, well-documented
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright-specific configuration patterns and best practices
  - **Skills Evaluated but Omitted**:
    - `frontend-ui-ux`: Not needed - this is infrastructure, not UI development

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 0.1, 0.3)
  - **Blocks**: Tasks 15-20 (E2E tests)
  - **Blocked By**: None (can start immediately)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/main.jsx` - App entry point (for baseURL config)
  - `frontend/vite.config.js` - Vite config (for DevServer config in Playwright)

  **API/Type References** (contracts to implement against):
  - `frontend/src/pages/Dashboard.jsx` - First E2E test target
  - `frontend/src/App.jsx` - Route configuration (for navigation tests)

  **Test References** (testing patterns to follow):
  - No existing E2E tests - create fresh following Playwright best practices

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Frontend page list (6 pages to test)

  **External References** (libraries and frameworks):
  - Official docs: https://playwright.dev/docs/intro - Playwright getting started
  - Example repo: https://github.com/microsoft/playwright-demo - Demo E2E tests

  **WHY Each Reference Matters**:
  - App entry point needed for Playwright baseURL configuration
  - Vite config needed for DevServer setup in tests
  - Page list needed to plan E2E test coverage

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] playwright.config.ts created in frontend/
  - [ ] package.json updated with test scripts (test:e2e, test:e2e:ui)
  - [ ] Chromium browser installed (`npx playwright install chromium`)
  - [ ] Example E2E test created (e2e/example.spec.ts)
  - [ ] `npm run test:e2e` → detects and runs tests (may fail)
  - [ ] `.gitignore` updated for playwright-report/

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Infrastructure Setup** (using Bash):
  ```bash
  # Agent runs:
  cd frontend && npx playwright --version
  # Assert: Playwright version displayed (e.g., Version 1.40.0)

  cd frontend && npx playwright test --help
  # Assert: Shows Playwright test options

  ls frontend/e2e/
  # Assert: example.spec.ts exists

  grep '"test:e2e"' frontend/package.json
  # Assert: Script exists in package.json

  npx playwright test --dry-run
  # Assert: Lists example.spec.ts test
  ```

  **Evidence to Capture**:
  - [ ] Playwright version output
  - [ ] Playwright test help output
  - [ ] List of E2E test files
  - [ ] package.json test scripts

  **Commit**: NO (group with Task 0.1 and 0.3)
  - Message: `feat(test): setup frontend E2E test infrastructure`
  - Files: frontend/playwright.config.ts, frontend/package.json, frontend/e2e/example.spec.ts
  - Pre-commit: None (E2E tests in separate wave)

---

- [ ] 0.3 Setup Performance Test Infrastructure

  **What to do**:
  - Install performance testing tools: `pip install pytest-benchmark locust`
  - Create `backend/tests/performance/` directory
  - Create `backend/tests/performance/conftest.py` with benchmark fixtures
  - Create example benchmark test: `backend/tests/performance/test_api_benchmark.py`
  - Create Locust load test file: `backend/tests/performance/load_test.py`
  - Configure pytest to skip benchmark tests by default (use --benchmark-only flag)

  **Must NOT do**:
  - NO: Setup advanced load testing (stress/soak/spike) - only basic load test
  - NO: Use external load testing services (Locust only)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Standard tool installation and configuration
  - **Skills**: `[]`
    - No specialized skills needed - pytest-benchmark and Locust are straightforward

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 0.1, 0.2)
  - **Blocks**: Tasks 21, 22 (performance tests)
  - **Blocked By**: None (can start immediately)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - No existing performance tests - create fresh

  **API/Type References** (contracts to implement against):
  - `backend/alerts/views.py:AlertViewSet` - API endpoints to benchmark
  - `backend/alerts/urls.py` - URL routes for load testing

  **Test References** (testing patterns to follow):
  - No existing patterns - create fresh

  **Documentation References** (specs and requirements):
  - User requirements: "basic performance test - API response time and concurrent load"
  - Performance baseline: GET <200ms, POST <500ms

  **External References** (libraries and frameworks):
  - Official docs: https://pytest-benchmark.readthedocs.io/ - pytest-benchmark usage
  - Official docs: https://locust.io/ - Locust load testing documentation

  **WHY Each Reference Matters**:
  - API views needed to know which endpoints to benchmark
  - URL routes needed for Locust load test configuration
  - Performance baseline needed for assertion criteria

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] pytest-benchmark and Locust installed
  - [ ] backend/tests/performance/ directory created
  - [ ] test_api_benchmark.py created with example benchmark
  - [ ] load_test.py created with Locust configuration
  - [ ] `pytest --benchmark-only` runs benchmark tests
  - [ ] `locust --help` shows Locust is installed

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Infrastructure Setup** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest --benchmark-only tests/performance/ -v
  # Assert: Detects test_api_benchmark.py (may fail if no API running)

  pip list | grep locust
  # Assert: locust package listed

  locust --help
  # Assert: Shows Locust help options

  ls backend/tests/performance/
  # Assert: test_api_benchmark.py and load_test.py exist
  ```

  **Evidence to Capture**:
  - [ ] pytest-benchmark help output
  - [ ] Locust help output
  - [ ] List of performance test files

  **Commit**: NO (group with Task 0.1 and 0.2)
  - Message: `feat(test): setup performance test infrastructure`
  - Files: backend/requirements.txt, backend/tests/performance/test_api_benchmark.py, backend/tests/performance/load_test.py
  - Pre-commit: None (performance tests in separate wave)


- [ ] 0.4 Setup E2E Test Data Preparation

  **What to do**:
  - Create `backend/management/commands/prepare_test_data.py` management command
  - Create `backend/management/commands/flush_test_data.py` management command
  - `prepare_test_data` command: Creates 50 alerts with varied statuses and severities
    - 15 firing alerts (5 critical, 5 warning, 5 info)
    - 15 resolved alerts (5 critical, 5 warning, 5 info)
    - 10 acknowledged alerts (3 critical, 3 warning, 4 info)
    - 10 pending alerts
  - `flush_test_data` command: Deletes all test data (Alert model only)
  - Add `__init__.py` to `management/commands/` if not exists
  - Test commands locally: `python manage.py prepare_test_data` and `python manage.py flush_test_data`

  **Must NOT do**:
  - NO: Use production database (use Django test database or explicit SQLite)
  - NO: Modify existing management commands
  - NO: Create user authentication data (use existing AllowAny in DEBUG)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Standard Django management command, well-documented
  - **Skills**: `[]`
    - No specialized skills needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 0.1, 0.2, 0.3)
  - **Blocks**: Tasks 15-20 (E2E tests)
  - **Blocked By**: None (can start immediately)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - Check if `backend/management/commands/` directory exists
  - Django docs: https://docs.djangoproject.com/en/stable/howto/custom-management-commands/ - Management command structure

  **API/Type References** (contracts to implement against):
  - `backend/alerts/models.py:Alert` - Alert model fields

  **Test References** (testing patterns to follow):
  - No existing patterns - create fresh

  **Documentation References** (specs and requirements):
  - User requirements: "E2E tests need test data"

  **External References** (libraries and frameworks):
  - Django docs: https://docs.djangoproject.com/en/stable/ref/django-admin/ - Management commands API

  **WHY Each Reference Matters**:
  - Alert model needed for field mapping
  - Management command docs for syntax

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] `management/commands/prepare_test_data.py` created
  - [ ] `management/commands/flush_test_data.py` created
  - [ ] Commands can be called: `python manage.py help` shows both commands
  - [ ] `python manage.py prepare_test_data` → creates 50 alerts
  - [ ] `python manage.py flush_test_data` → deletes all alerts
  - [ ] Created alerts have varied statuses (firing, resolved, acknowledged, pending)
  - [ ] Created alerts have varied severities (critical, warning, info)

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Management Commands** (using Bash):
  ```bash
  # Agent runs:
  cd backend && python manage.py help | grep prepare_test_data
  # Assert: Shows prepare_test_data command

  cd backend && python manage.py prepare_test_data
  # Assert: No errors, creates 50 alerts

  cd backend && python manage.py shell -c "from alerts.models import Alert; print(Alert.objects.count())"
  # Assert: Returns 50

  cd backend && python manage.py flush_test_data
  # Assert: No errors

  cd backend && python manage.py shell -c "from alerts.models import Alert; print(Alert.objects.count())"
  # Assert: Returns 0
  ```

  **Evidence to Capture**:
  - [ ] `python manage.py help` output showing commands
  - [ ] Alert count after prepare_test_data (50)
  - [ ] Alert count after flush_test_data (0)

  **Commit**: YES (group with Tasks 0.1-0.3)
  - Message: `test(data): add management commands for E2E test data preparation`
  - Files: backend/management/commands/prepare_test_data.py, backend/management/commands/flush_test_data.py
  - Pre-commit: `python manage.py prepare_test_data && python manage.py flush_test_data`

---

- [ ] 1. Create Core Model Fixtures (Alert, User, Integration, Webhook)

  **What to do**:
  - Create `backend/conftest.py` (global fixtures file, NOT backend/tests/conftest.py)
  - Create `alert_fixture` using factory_boy for Alert model
  - Create `user_fixture` for User model (admin, analyst, viewer roles)
  - Create `integration_fixture` for IntegrationConfig model
  - Create `webhook_fixture` for WebhookEndpoint model
  - Add relationship fixtures (alert_with_acknowledgment, etc.)
  - Ensure fixtures create valid data (all required fields)

  **Must NOT do**:
  - NO: Create fixtures for entities beyond 4 core entities (Alert, User, Integration, Webhook)
  - NO: Create fixtures for non-existent models (only models in alerts/models.py)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Multiple fixtures with complex relationships, needs careful data modeling
  - **Skills**: `[]`
    - No specialized skills needed - factory_boy and pytest are straightforward

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential (depends on Task 0.1)
  - **Blocks**: All backend tests (Tasks 4-10, 11-14)
  - **Blocked By**: Task 0.1 (backend pytest setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/alerts/tests/test_normalizer.py:15-30` - Mock data patterns
  - `backend/alerts/models.py` - Model definitions for required fields

  **API/Type References** (contracts to implement against):
  - `backend/alerts/models.py:Alert` - Alert model fields (fingerprint, severity, status, source)
  - `backend/alerts/models.py:User` - User model fields (email, role)
  - `backend/alerts/models.py:IntegrationConfig` - Integration model fields (source, credentials)
  - `backend/alerts/models.py:WebhookEndpoint` - Webhook model fields (endpoint_url, secret_key)

  **Test References** (testing patterns to follow):
  - `backend/ai_analysis/tests/test_ai_analysis.py` - Existing test setup patterns

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Model relationships and field definitions

  **External References** (libraries and frameworks):
  - Official docs: https://factoryboy.readthedocs.io/en/latest/ - factory_boy patterns
  - Official docs: https://docs.pytest.org/en/stable/fixture.html - pytest fixture syntax

  **WHY Each Reference Matters**:
  - Model definitions needed for fixture field mapping
  - Existing mock data patterns for consistency
  - factory_boy docs for complex relationships

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] conftest.py created in backend/ with all fixtures
  - [ ] alert_fixture creates valid Alert (all required fields)
  - [ ] user_fixture creates valid User (email, role)
  - [ ] integration_fixture creates valid IntegrationConfig (source, credentials JSON)
  - [ ] webhook_fixture creates valid WebhookEndpoint (endpoint_url)
  - [ ] `pytest --fixtures` lists all custom fixtures
  - [ ] Test using fixtures passes (e.g., `pytest backend/alerts/tests/ -v`)

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Fixtures** (using Bash):
  ```bash
  # Agent runs:
  cd backend && python -c "from conftest import alert_fixture; alert = alert_fixture(); print(alert.id)"
  # Assert: Creates valid alert with UUID

  cd backend && python -c "from tests.conftest import user_fixture; user = user_fixture(); print(user.email)"
  # Assert: Creates valid user with email

  pytest --fixtures | grep alert_fixture
  # Assert: Shows alert_fixture in fixture list

  pytest backend/alerts/tests/test_normalizer.py -v
  # Assert: Existing tests still pass with new fixtures
  ```

  **Evidence to Capture**:
  - [ ] Fixture creation output (UUIDs, emails)
  - [ ] pytest --fixtures output
  - [ ] Test run output showing fixtures used

  **Commit**: YES
  - Message: `test(tests): add core model fixtures (Alert, User, Integration, Webhook)`
  - Files: backend/conftest.py
  - Pre-commit: `pytest backend/alerts/tests/ -v`

---

- [ ] 2. Backend Unit Tests - Alert Views

  **What to do**:
  - Create `backend/alerts/tests/test_views.py`
  - Test AlertViewSet: list, create, retrieve, update, destroy
  - Test custom actions: acknowledge, bulk_acknowledge
  - Test filtering: by status, severity, source
  - Test pagination
  - Use APIClient for API calls
  - Mock external dependencies (AI analysis engine)
  - Use fixtures for test data

  **Must NOT do**:
  - NO: Test private methods or internal implementation details
  - NO: Write more than 1 test case per endpoint (keep it focused)
  - NO: Test negative paths extensively (save for integration tests)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Multiple API endpoints to test, requires DRF knowledge
  - **Skills**: `[]`
    - No specialized skills needed - Django REST Framework testing is standard

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 3-10)
  - **Blocks**: Tasks 11-14 (integration tests)
  - **Blocked By**: Task 1 (fixtures)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/alerts/views.py:AlertViewSet` - View class and actions
  - `backend/alerts/tests/test_normalizer.py` - Test structure patterns

  **API/Type References** (contracts to implement against):
  - `backend/alerts/serializers.py:AlertSerializer` - Request/response schemas
  - `backend/alerts/urls.py:/api/v1/alerts/` - URL routing

  **Test References** (testing patterns to follow):
  - Django docs: https://docs.djangoproject.com/en/stable/topics/testing/advanced/#testing-api-clients - APIClient usage

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - API endpoint list (/api/v1/alerts/ endpoints)

  **External References** (libraries and frameworks):
  - Django docs: https://docs.djangoproject.com/en/stable/topics/testing/ - Django testing
  - DRF docs: https://www.django-rest-framework.org/api-guide/testing/ - DRF testing

  **WHY Each Reference Matters**:
  - View implementation needed to understand endpoints to test
  - Serializers needed for request/response validation
  - URL routing needed for API client calls

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] test_views.py created in backend/alerts/tests/
  - [ ] Test for GET /api/v1/alerts/ (list) → 200 OK, returns alerts
  - [ ] Test for POST /api/v1/alerts/ (create) → 201 CREATED, returns alert
  - [ ] Test for GET /api/v1/alerts/{id}/ (retrieve) → 200 OK
  - [ ] Test for POST /api/v1/alerts/{id}/acknowledge/ → 200 OK, status updated
  - [ ] Test filtering by status: `?status=firing` → returns only firing alerts
  - [ ] Test filtering by severity: `?severity=critical` → returns only critical alerts
  - [ ] `pytest backend/alerts/tests/test_views.py -v` → All tests PASS

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For API Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest alerts/tests/test_views.py -v --cov=alerts --cov-report=term-missing
  # Assert: All tests pass (0 failures)
  # Assert: Coverage for alerts.views >= 70% (will increase with more tests)

  cd backend && python -m pytest alerts/tests/test_views.py::TestAlertViewSet::test_list_alerts -v
  # Assert: Individual test passes
  ```

  **Evidence to Capture**:
  - [ ] pytest test output
  - [ ] Coverage report
  - [ ] Individual test verification

  **Commit**: YES
  - Message: `test(alerts): add unit tests for AlertViewSet`
  - Files: backend/alerts/tests/test_views.py
  - Pre-commit: `pytest backend/alerts/tests/test_views.py -v`

---

- [ ] 3. Backend Unit Tests - Webhook Views

  **What to do**:
  - Create `backend/alerts/tests/test_webhooks.py`
  - Test PrometheusWebhookView: valid webhook payload → creates alerts
  - Test GrafanaWebhookView: valid webhook payload → creates alerts
  - Test HuaweiWebhookView: valid webhook payload → creates alerts
  - Test GenericWebhookView: valid JSON payload → creates alerts
  - Test invalid payload handling → returns 400 Bad Request
  - Test deduplication: same fingerprint → updates existing alert
  - Use APIClient for HTTP calls
  - Use fixtures for test data

  **Must NOT do**:
  - NO: Test webhook delivery from external services (that's integration)
  - NO: Test UI for webhook configuration (that's E2E)
  - NO: Write more than 1 test case per webhook type

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Multiple webhook endpoints with different payload formats
  - **Skills**: `[]`
    - No specialized skills needed - standard Django testing

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 2, 4-10)
  - **Blocks**: Tasks 11-14 (integration tests)
  - **Blocked By**: Task 1 (fixtures)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/alerts/views.py:PrometheusWebhookView` - Webhook view implementation
  - `backend/alerts/normalizers.py` - Payload normalization logic

  **API/Type References** (contracts to implement against):
  - `backend/alerts/schema.py:NormalizedAlert` - Expected alert schema
  - `backend/alerts/urls.py:/webhook/` - Webhook URL routing

  **Test References** (testing patterns to follow):
  - `backend/integrations/tests/test_clients.py` - External client test patterns

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Webhook endpoint list (4 webhook endpoints)

  **External References** (libraries and frameworks):
  - Prometheus docs: https://prometheus.io/docs/alerting/latest/configuration/#webhook_config - Prometheus webhook payload
  - Grafana docs: https://grafana.com/docs/grafana/latest/alerting/notifications/ - Grafana webhook format

  **WHY Each Reference Matters**:
  - Webhook view implementation needed to understand payload handling
  - Normalizer logic needed to verify payload transformation
  - External webhook payload docs for valid test data

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] test_webhooks.py created in backend/alerts/tests/
  - [ ] Test Prometheus webhook: valid payload → creates alert, status 201
  - [ ] Test Grafana webhook: valid payload → creates alert, status 201
  - [ ] Test Huawei webhook: valid payload → creates alert, status 201
  - [ ] Test Generic webhook: valid JSON → creates alert, status 201
  - [ ] Test invalid payload → returns 400 Bad Request
  - [ ] Test deduplication: same fingerprint → updates existing alert
  - [ ] `pytest backend/alerts/tests/test_webhooks.py -v` → All tests PASS

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Webhook Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest alerts/tests/test_webhooks.py -v
  # Assert: All tests pass (0 failures)

  cd backend && python -m pytest alerts/tests/test_webhooks.py::TestPrometheusWebhook::test_valid_webhook -v
  # Assert: Individual test passes
  ```

  **Evidence to Capture**:
  - [ ] pytest test output
  - [ ] Individual test verification

  **Commit**: YES
  - Message: `test(alerts): add unit tests for webhook views`
  - Files: backend/alerts/tests/test_webhooks.py
  - Pre-commit: `pytest backend/alerts/tests/test_webhooks.py -v`

---

- [ ] 4. Backend Unit Tests - AI Analysis Views

  **What to do**:
  - Create `backend/ai_analysis/tests/test_views.py` (or extend existing)
  - Test AnalyzeAlertView: single alert analysis → returns AI result
  - Test BatchAnalyzeView: multiple alerts → returns batch results
  - Test CorrelateAlertsView: correlation analysis → returns correlation groups
  - Test SummarizeAlertsView: summary generation → returns summary text
  - Mock external AI service calls (use unittest.mock)
  - Use fixtures for test data
  - Test error handling (AI service unavailable)


  **Test AI service unavailable → returns 503 Service Unavailable

  **Mock Strategy Example**:
  ```python
  # Example: Mocking AI analysis engine
  from unittest.mock import patch, MagicMock
  
  @patch('ai_analysis.engine.AIAnalysisEngine.analyze')
  def test_analyze_single_alert(self, mock_analyze):
      # Configure mock return value
      mock_analyze.return_value = {
          'classification': 'performance',
          'confidence': 0.85,
          'correlation_group': None,
          'root_cause': 'High CPU usage on server-1',
          'summary': 'Multiple performance alerts detected for server-1',
          'analyzed_at': datetime.now()
      }
      
      # Test the endpoint
      alert = alert_fixture()
      alert.save()
      
      response = self.client.post(f'/api/v1/ai/analyze/', {'alert_id': alert.id})
      
      # Verify mock was called
      self.assertTrue(mock_analyze.called)
      # Verify response
      self.assertEqual(response.status_code, 200)
      self.assertIn('classification', response.data)
  ```
  
  Use `@patch` decorator to mock at the API boundary level.

  **Must NOT do**:

  - NO: Test actual AI analysis logic (that's in engine.py, not views)
  - NO: Test AI model performance (that's performance testing)
  - NO: Write more than 1 test case per analysis endpoint

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: AI endpoints with external dependencies
  - **Skills**: `[]`
    - No specialized skills needed - standard mock testing

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 2-3, 5-10)
  - **Blocks**: Tasks 11-14 (integration tests)
  - **Blocked By**: Task 1 (fixtures)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/ai_analysis/views.py:AnalyzeAlertView` - AI view implementation
  - `backend/ai_analysis/tests/test_ai_analysis.py` - Existing AI test patterns

  **API/Type References** (contracts to implement against):
  - `backend/ai_analysis/engine.py:AIAnalysisEngine` - Engine interface
  - `backend/alerts/urls.py:/api/v1/ai/` - AI analysis URL routing

  **Test References** (testing patterns to follow):
  - unittest.mock docs: https://docs.python.org/3/library/unittest.mock.html - Mock usage

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - AI analysis endpoint list (4 endpoints)

  **External References** (libraries and frameworks):
  - Django docs: https://docs.djangoproject.com/en/stable/topics/testing/tools/#django.test.Client - Client usage

  **WHY Each Reference Matters**:
  - AI view implementation needed to understand API contracts
  - Existing test patterns for consistency
  - Mock docs for external service mocking

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] test_views.py created or extended in backend/ai_analysis/tests/
  - [ ] Test single alert analysis: POST /analyze/ → returns AI result
  - [ ] Test batch analysis: POST /analyze/batch/ → returns batch results
  - [ ] Test correlation: POST /correlate/ → returns correlation groups
  - [ ] Test summary: POST /summarize/ → returns summary text
  - [ ] Test AI service unavailable → returns 503 Service Unavailable
  - [ ] `pytest backend/ai_analysis/tests/test_views.py -v` → All tests PASS

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For AI Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest ai_analysis/tests/test_views.py -v
  # Assert: All tests pass (0 failures)
  # Assert: AI service calls are mocked (no actual AI calls)
  ```

  **Evidence to Capture**:
  - [ ] pytest test output
  - [ ] Mock verification output

  **Commit**: YES
  - Message: `test(ai): add unit tests for AI analysis views`
  - Files: backend/ai_analysis/tests/test_views.py
  - Pre-commit: `pytest backend/ai_analysis/tests/test_views.py -v`

---

- [ ] 5. Backend Unit Tests - Integration Views

  **What to do**:
  - Create `backend/integrations/tests/test_views.py`
  - Test IntegrationSourceViewSet: list, create, retrieve, update, destroy
  - Test IntegrationSourceViewSet.test action: test connection → returns success
  - Test WebhookEndpointViewSet: list, create, by_source
  - Test SyncHistoryViewSet: list, retrieve
  - Use APIClient for API calls
  - Use fixtures for test data
  - Test JSON validation for credentials field

  **Must NOT do**:
  - NO: Test actual external service connections (that's integration testing)
  - NO: Test webhook delivery from configured integrations (that's too complex)
  - NO: Write more than 1 test case per endpoint

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Multiple CRUD endpoints with validation
  - **Skills**: `[]`
    - No specialized skills needed - standard DRF testing

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 2-4, 6-10)
  - **Blocks**: Tasks 11-14 (integration tests)
  - **Blocked By**: Task 1 (fixtures)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/integrations/views.py:IntegrationSourceViewSet` - View implementation
  - `backend/integrations/serializers.py` - Serializer validation

  **API/Type References** (contracts to implement against):
  - `backend/alerts/models.py:IntegrationConfig` - Integration model
  - `backend/alerts/urls.py:/api/v1/integrations/` - URL routing

  **Test References** (testing patterns to follow):
  - `backend/integrations/tests/test_clients.py` - Existing integration test patterns

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Integration endpoint list (8 endpoints)

  **External References** (libraries and frameworks):
  - DRF docs: https://www.django-rest-framework.org/api-guide/serializers/ - Serializer validation

  **WHY Each Reference Matters**:
  - View implementation needed to understand endpoints
  - Serializer needed for validation testing
  - URL routing for API client calls

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] test_views.py created in backend/integrations/tests/
  - [ ] Test GET /api/v1/integrations/ → returns list of integrations
  - [ ] Test POST /api/v1/integrations/ → creates integration, returns 201
  - [ ] Test POST /api/v1/integrations/test/ → returns success/failure
  - [ ] Test GET /api/v1/webhooks/ → returns list of webhooks
  - [ ] Test GET /api/v1/webhooks/by_source/?source=prometheus → filtered list
  - [ ] Test JSON validation: invalid JSON → returns 400 Bad Request
  - [ ] `pytest backend/integrations/tests/test_views.py -v` → All tests PASS

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Integration Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest integrations/tests/test_views.py -v --cov=integrations
  # Assert: All tests pass (0 failures)
  # Assert: Coverage for integrations >= 70%
  ```

  **Evidence to Capture**:
  - [ ] pytest test output
  - [ ] Coverage report

  **Commit**: YES
  - Message: `test(integrations): add unit tests for integration views`
  - Files: backend/integrations/tests/test_views.py
  - Pre-commit: `pytest backend/integrations/tests/test_views.py -v`

---

- [ ] 6-10. Backend Unit Tests - Models, Serializers, Normalizers (5 tasks in parallel)

  **What to do**:
  - **Task 6**: Test Alert model methods, properties, and str representation
  - **Task 7**: Test User model methods, role checking
  - **Task 8**: Test AlertSerializer validation, field constraints
  - **Task 9**: Test AlertNormalizer transformation logic (extend existing test_normalizer.py)
  - **Task 10**: Test Deduplicator fingerprint logic

  **Must NOT do**:
  - NO: Test private methods extensively (focus on public methods)
  - NO: Write more than 3 tests per model/serializer
  - NO: Duplicate existing tests in test_normalizer.py

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Simple model/serializer tests, straightforward
  - **Skills**: `[]`
    - No specialized skills needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 2-5)
  - **Blocks**: Tasks 11-14 (integration tests)
  - **Blocked By**: Task 1 (fixtures)

  **Acceptance Criteria**:

  **For Model Tests**:
  - [ ] Alert model: test str() returns title
  - [ ] Alert model: test is_active property based on status
  - [ ] User model: test role checking methods (is_admin, is_analyst, is_viewer)
  - [ ] User model: test full_name property

  **For Serializer Tests**:
  - [ ] AlertSerializer: test required fields validation
  - [ ] AlertSerializer: test severity choice validation
  - [ ] AlertSerializer: test invalid severity → error

  **For Normalizer Tests**:
  - [ ] PrometheusTransformer: test_alert_extraction from payload
  - [ ] GrafanaTransformer: test_alert_extraction from payload
  - [ ] HuaweiTransformer: test_alert_extraction from payload
  - [ ] Deduplicator: test_fingerprint_generation consistent for same alert

  **Automated Verification**:
  ```bash
  pytest backend/alerts/tests/test_models.py -v
  pytest backend/alerts/tests/test_serializers.py -v
  pytest backend/alerts/tests/test_normalizer.py -v
  # All tests PASS
  ```

  **Commit**: YES (group all 5 tasks)
  - Message: `test(alerts): add unit tests for models, serializers, normalizers`
  - Files: backend/alerts/tests/test_models.py, backend/alerts/tests/test_serializers.py (extend test_normalizer.py)
  - Pre-commit: `pytest backend/alerts/tests/test_models.py backend/alerts/tests/test_serializers.py backend/alerts/tests/test_normalizer.py -v`

---

- [ ] 11-14. Backend Integration Tests (4 tasks in parallel)

  **What to do**:
  - **Task 11**: End-to-end alert flow: webhook → create → AI analysis → acknowledge
  - **Task 12**: Integration configuration flow: create → test → enable → receive webhook
  - **Task 13**: Bulk operations: create multiple alerts → bulk acknowledge
  - **Task 14**: Database integration: test with actual database (not in-memory)

  **Must NOT do**:
  - NO: Test external service connectivity (use mocks)
  - NO: Test UI flows (that's E2E)
  - NO: Write more than 1 integration test scenario per task

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Complex multi-step flows
  - **Skills**: `[]`
    - No specialized skills needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (after Tasks 2-10)
  - **Blocks**: Tasks 21, 22 (performance tests)
  - **Blocked By**: Tasks 2-10 (unit tests)

  **Acceptance Criteria**:

  **For Task 11 (Alert Flow)**:
  - [ ] Send Prometheus webhook payload
  - [ ] Verify alert created in database
  - [ ] Trigger AI analysis
  - [ ] Verify AI result stored
  - [ ] Acknowledge alert
  - [ ] Verify status updated to acknowledged

  **For Task 12 (Integration Flow)**:
  - [ ] Create integration config
  - [ ] Test connection (mock success)
  - [ ] Enable integration
  - [ ] Send webhook for that integration
  - [ ] Verify alert linked to integration

  **For Task 13 (Bulk Operations)**:
  - [ ] Create 5 alerts via fixtures
  - [ ] Call bulk acknowledge endpoint
  - [ ] Verify all 5 updated to acknowledged
  - [ ] Verify only firing alerts acknowledged (not resolved)

  **For Task 14 (Database)**:
  - [ ] Run with actual database (SQLite or PostgreSQL)
  - [ ] Test transaction rollback on error
  - [ ] Test foreign key constraints

  **Automated Verification**:
  ```bash
  pytest backend/alerts/tests/test_integration.py -v --db=sqlite
  pytest backend/alerts/tests/test_integration.py -v --db=postgresql
  # All tests PASS
  ```

  **Commit**: YES (group all 4 tasks)
  - Message: `test(alerts): add integration tests for multi-step flows`
  - Files: backend/alerts/tests/test_integration.py
  - Pre-commit: `pytest backend/alerts/tests/test_integration.py -v`

---

- [ ] 15. Frontend E2E Test - Dashboard Page

  **What to do**:
  - Create `frontend/e2e/dashboard.spec.ts`
  - Navigate to `/` (Dashboard)
  - Verify stat cards display (total alerts, active alerts, resolved, critical)
  - Verify severity chart displays (pie chart)
  - Verify recent alerts table shows 5 alerts
  - Verify clicking alert navigates to detail page
  - Verify quick action buttons work (Alert List, Integration, Analytics, Settings)
  - Use Playwright assertions

  **Must NOT do**:
  - NO: Test every single UI element (focus on happy path)
  - NO: Test negative paths (missing data, errors)
  - NO: Test responsive design (that's out of scope)
  - NO: Write more than 1 E2E test for Dashboard

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Single page E2E test, straightforward
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright-specific API and best practices
  - **Skills Evaluated but Omitted**:
    - `frontend-ui-ux`: Not needed - this is testing existing UI, not building it

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 16-20)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/Dashboard.jsx` - Page implementation
  - `frontend/src/components/StatCard.jsx` - Stat card component
  - `frontend/src/components/SeverityChart.jsx` - Chart component
  - `frontend/src/components/AlertTable.jsx` - Table component

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/writing-tests - Playwright test syntax

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Dashboard page features (stat cards, chart, recent alerts)

  **External References** (libraries and frameworks):
  - Playwright docs: https://playwright.dev/docs/locators - Locators
  - Playwright docs: https://playwright.dev/docs/assertions - Assertions

  **WHY Each Reference Matters**:
  - Page implementation needed to identify elements to test
  - Component structure needed for locator strategy
  - Playwright docs for API syntax

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] dashboard.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/` successfully
  - [ ] Test verifies 4 stat cards display with values
  - [ ] Test verifies severity chart displays
  - [ ] Test verifies recent alerts table shows data
  - [ ] Test verifies clicking alert navigates to detail page
  - [ ] Test verifies quick action buttons navigate correctly
  - [ ] `npx playwright test dashboard.spec.ts` → Test PASSES

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For E2E Tests** (using Playwright):
  ```bash
  # Agent runs:
  cd frontend && npx playwright test e2e/dashboard.spec.ts --headed=false --project=chromium
  # Assert: Test passes (0 failures)
  # Screenshot saved to playwright-report/ on failure
  ```

  **Evidence to Capture**:
  - [ ] Playwright test output
  - [ ] Screenshot (if test fails)

  **Commit**: YES
  - Message: `test(e2e): add Dashboard page E2E test`
  - Files: frontend/e2e/dashboard.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/dashboard.spec.ts`

---

- [ ] 16. Frontend E2E Test - Alert List Page

  **What to do**:
  - Create `frontend/e2e/alert-list.spec.ts`
  - Navigate to `/alerts` (Alert List)
  - Verify alerts table displays
  - Test filtering by status (Firing, Resolved)
  - Test filtering by severity (Critical, Warning)
  - Test pagination (next/prev buttons)
  - Test bulk acknowledge action
  - Verify clicking alert navigates to detail page
  - Use Playwright assertions

  **Must NOT do**:
  - NO: Test every filter combination (focus on happy path)
  - NO: Test edge cases (empty results, API errors)
  - NO: Write more than 1 E2E test for Alert List

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Single page E2E test with standard patterns
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright API

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 15, 17-20)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/AlertList.jsx` - Page implementation
  - `frontend/src/components/AlertTable.jsx` - Table component

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/alerts)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/input - Form interaction

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Alert List page features (filtering, pagination, bulk actions)

  **External References** (libraries and frameworks):
  - Playwright docs: https://playwright.dev/docs/selectors - Selectors

  **WHY Each Reference Matters**:
  - Page implementation needed for element identification
  - Table component for data interaction
  - Playwright docs for form/selector APIs

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] alert-list.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/alerts` successfully
  - [ ] Test verifies alerts table displays
  - [ ] Test verifies status filter works (select firing → shows only firing)
  - [ ] Test verifies severity filter works (select critical → shows only critical)
  - [ ] Test verifies pagination works (click next → shows next page)
  - [ ] Test verifies bulk acknowledge works (select alerts → click acknowledge)
  - [ ] Test verifies clicking alert navigates to detail page
  - [ ] `npx playwright test e2e/alert-list.spec.ts` → Test PASSES

  **Automated Verification**:
  ```bash
  cd frontend && npx playwright test e2e/alert-list.spec.ts --headed=false --project=chromium
  # Test passes (0 failures)
  ```

  **Commit**: YES
  - Message: `test(e2e): add Alert List page E2E test`
  - Files: frontend/e2e/alert-list.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/alert-list.spec.ts`

---

- [ ] 17. Frontend E2E Test - Alert Detail Page

  **What to do**:
  - Create `frontend/e2e/alert-detail.spec.ts`
  - Navigate to `/alerts/{id}` (Alert Detail)
  - Verify alert information displays (title, description, severity, status)
  - Verify labels display
  - Verify annotations display
  - Verify raw data JSON displays
  - Test acknowledge button (only if status is firing)
  - Verify status updates to acknowledged after click
  - Use Playwright assertions

  **Must NOT do**:
  - NO: Test non-existent alert ID (that's negative path)
  - NO: Test data loading states (that's unit test)
  - NO: Write more than 1 E2E test for Alert Detail

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Single page E2E test
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright API

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 15-16, 18-20)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/AlertDetail.jsx` - Page implementation

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/alerts/:id)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/navigation - Navigation

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Alert Detail page features (info, labels, annotations, acknowledge)

  **External References** (libraries and frameworks):
  - Playwright docs: https://playwright.dev/docs/api-testing - API mocking

  **WHY Each Reference Matters**:
  - Page implementation for element identification
  - Route param handling

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] alert-detail.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/alerts/{id}` successfully (with valid alert ID from fixture)
  - [ ] Test verifies alert title and description display
  - [ ] Test verifies severity and status badges display
  - [ ] Test verifies labels list displays
  - [ ] Test verifies annotations display
  - [ ] Test verifies raw data JSON displays
  - [ ] Test verifies acknowledge button works (if firing)
  - [ ] Test verifies status updates after acknowledge
  - [ ] `npx playwright test e2e/alert-detail.spec.ts` → Test PASSES

  **Automated Verification**:
  ```bash
  cd frontend && npx playwright test e2e/alert-detail.spec.ts --headed=false --project=chromium
  # Test passes (0 failures)
  ```

  **Commit**: YES
  - Message: `test(e2e): add Alert Detail page E2E test`
  - Files: frontend/e2e/alert-detail.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/alert-detail.spec.ts`

---

- [ ] 18. Frontend E2E Test - Integration Page

  **What to do**:
  - Create `frontend/e2e/integration.spec.ts`
  - Navigate to `/integrations` (Integration)
  - Verify integration list displays
  - Test adding new integration (fill form, click add)
  - Test template auto-fill (select Prometheus → JSON template fills)
  - Test enable/disable toggle
  - Test delete integration
  - Use Playwright assertions

  **Must NOT do**:
  - NO: Test invalid JSON validation (that's negative path)
  - NO: Test connection failure (that's integration test)
  - NO: Write more than 1 E2E test for Integration

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Single page E2E test with form interaction
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright API

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 15-17, 19-20)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/Integration.jsx` - Page implementation

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/integrations)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/frames - Iframes/JSON editor

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Integration page features (list, add, enable/disable, delete)

  **External References** (libraries and frameworks):
  - Playwright docs: https://playwright.dev/docs/api-testing - Mock API responses

  **WHY Each Reference Matters**:
  - Page implementation for element identification
  - Form flow for testing user interaction

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] integration.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/integrations` successfully
  - [ ] Test verifies integration list displays
  - [ ] Test verifies clicking "Add Integration" opens modal
  - [ ] Test verifies filling form (name, type) works
  - [ ] Test verifies template auto-fills on type selection
  - [ ] Test verifies clicking "Add" creates integration
  - [ ] Test verifies enable/disable toggle works
  - [ ] Test verifies delete button works
  - [ ] `npx playwright test e2e/integration.spec.ts` → Test PASSES

  **Automated Verification**:
  ```bash
  cd frontend && npx playwright test e2e/integration.spec.ts --headed=false --project=chromium
  # Test passes (0 failures)
  ```

  **Commit**: YES
  - Message: `test(e2e): add Integration page E2E test`
  - Files: frontend/e2e/integration.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/integration.spec.ts`

---

- [ ] 19. Frontend E2E Test - Analytics Page

  **What to do**:
  - Create `frontend/e2e/analytics.spec.ts`
  - Navigate to `/analytics` (Analytics)
  - Verify page displays (may have placeholder charts)
  - Verify system health metrics display (availability, response rate, resolution rate)
  - Use Playwright assertions

  **Must NOT do**:
  - NO: Test chart interactions (charts are placeholders)
  - NO: Test data accuracy (that's integration test)
  - NO: Write more than 1 E2E test for Analytics

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Simple page test, limited functionality
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright API

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 15-18, 20)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/Analytics.jsx` - Page implementation

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/analytics)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/assertions - Text/content assertions

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Analytics page features (charts, health metrics)

  **External References** (libraries and frameworks):
  - N/A (simple page test)

  **WHY Each Reference Matters**:
  - Page implementation for element identification
  - Health metrics to verify

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] analytics.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/analytics` successfully
  - [ ] Test verifies page displays without errors
  - [ ] Test verifies system availability metric displays
  - [ ] Test verifies alert response rate metric displays
  - [ ] Test verifies issue resolution rate metric displays
  - [ ] `npx playwright test e2e/analytics.spec.ts` → Test PASSES

  **Automated Verification**:
  ```bash
  cd frontend && npx playwright test e2e/analytics.spec.ts --headed=false --project=chromium
  # Test passes (0 failures)
  ```

  **Commit**: YES
  - Message: `test(e2e): add Analytics page E2E test`
  - Files: frontend/e2e/analytics.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/analytics.spec.ts`

---

- [ ] 20. Frontend E2E Test - Settings Page

  **What to do**:
  - Create `frontend/e2e/settings.spec.ts`
  - Navigate to `/settings` (Settings)
  - Verify refresh interval control works
  - Verify theme toggle works (light/dark/auto)
  - Test save settings button
  - Test restore defaults button
  - Use Playwright assertions
  - Verify localStorage updates

  **Must NOT do**:
  - NO: Test browser notification permission (that's OS-level)
  - NO: Test every single setting (focus on key settings)
  - NO: Write more than 1 E2E test for Settings

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Single page E2E test with simple interactions
  - **Skills**: `["playwright"]`
    - `playwright`: Essential for Playwright API

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 2 (with Tasks 15-19)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 0.2 (Playwright setup)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `frontend/src/pages/Settings.jsx` - Page implementation

  **API/Type References** (contracts to implement against):
  - `frontend/src/App.jsx` - Route configuration (/settings)

  **Test References** (testing patterns to follow):
  - Playwright docs: https://playwright.dev/docs/local-storage - LocalStorage API

  **Documentation References** (specs and requirements):
  - `AI_CONTEXT.md` - Settings page features (refresh interval, theme, notifications)

  **External References** (libraries and frameworks):
  - N/A (simple page test)

  **WHY Each Reference Matters**:
  - Page implementation for element identification
  - LocalStorage usage verification

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] settings.spec.ts created in frontend/e2e/
  - [ ] Test navigates to `/settings` successfully
  - [ ] Test verifies refresh interval control displays
  - [ ] Test verifies changing refresh interval works
  - [ ] Test verifies theme toggle displays (light/dark/auto)
  - [ ] Test verifies changing theme works (visual change)
  - [ ] Test verifies save settings button saves to localStorage
  - [ ] Test verifies restore defaults button clears localStorage
  - [ ] `npx playwright test e2e/settings.spec.ts` → Test PASSES

  **Automated Verification**:
  ```bash
  cd frontend && npx playwright test e2e/settings.spec.ts --headed=false --project=chromium
  # Test passes (0 failures)
  ```

  **Commit**: YES
  - Message: `test(e2e): add Settings page E2E test`
  - Files: frontend/e2e/settings.spec.ts
  - Pre-commit: `cd frontend && npx playwright test e2e/settings.spec.ts`

---

- [ ] 21. Backend Performance Tests - API Response Time Benchmark

  **What to do**:
  - Create `backend/tests/performance/test_api_benchmark.py`
  - Benchmark GET /api/v1/alerts/ (list) - expect <200ms median
  - Benchmark GET /api/v1/alerts/{id}/ (retrieve) - expect <200ms median
  - Benchmark POST /api/v1/alerts/ (create) - expect <500ms median
  - Benchmark POST /api/v1/alerts/{id}/acknowledge/ - expect <500ms median
  - Benchmark GET /api/v1/alerts/stats/ (stats) - expect <200ms median
  - Use pytest-benchmark for measurement
  - Use fixtures for test data
  **Test Data Preparation**:
  - Before running benchmarks, prepare 100+ alert records
  - Use `python manage.py prepare_test_data` (from Task 0.4) or create separate perf data command
  - Verify data exists: `python manage.py shell -c "from alerts.models import Alert; print(Alert.objects.count())"` → returns >=100
  - If using separate database, ensure it's populated

  
  - Configure benchmark rounds (e.g., 100 iterations)

  **Must NOT do**:
  - NO: Benchmark every single endpoint (focus on key endpoints)
  - NO: Benchmark with large datasets (use small dataset)
  - NO: Set unrealistic performance targets (use <200ms for GET, <500ms for POST)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Performance testing requires benchmark tool knowledge
  - **Skills**: `[]`
    - No specialized skills needed - pytest-benchmark is straightforward

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (after Tasks 2-20)
  - **Blocks**: Task 22 (load test), Task 23 (CI/CD)
  - **Blocked By**: Tasks 2-10 (backend tests)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - `backend/alerts/views.py:AlertViewSet` - Views to benchmark
  - `backend/ai_analysis/views.py` - AI views to benchmark

  **API/Type References** (contracts to implement against):
  - `backend/alerts/urls.py` - URL routing for benchmark targets

  **Test References** (testing patterns to follow):
  - pytest-benchmark docs: https://pytest-benchmark.readthedocs.io/ - Benchmark syntax

  **Documentation References** (specs and requirements):
  - User requirements: "API response time benchmark"

  **External References** (libraries and frameworks):
  - pytest-benchmark docs: https://pytest-benchmark.readthedocs.io/en/stable/ - Usage examples

  **WHY Each Reference Matters**:
  - View implementation for benchmarking target identification
  - URL routing for API client calls
  - pytest-benchmark docs for syntax

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] test_api_benchmark.py created in backend/tests/performance/
  - [ ] Benchmark GET /api/v1/alerts/ → median < 200ms
  - [ ] Benchmark GET /api/v1/alerts/{id}/ → median < 200ms
  - [ ] Benchmark POST /api/v1/alerts/ → median < 500ms
  - [ ] Benchmark POST /api/v1/alerts/{id}/acknowledge/ → median < 500ms
  - [ ] Benchmark GET /api/v1/alerts/stats/ → median < 200ms
  - [ ] Benchmark results saved to JSON
  - [ ] `pytest --benchmark-only backend/tests/performance/test_api_benchmark.py -v` → All benchmarks PASS

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Performance Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && pytest tests/performance/test_api_benchmark.py --benchmark-only --benchmark-json=benchmark_results.json
  # Assert: All median times < threshold (GET <200ms, POST <500ms)
  # Assert: benchmark_results.json created

  cat benchmark_results.json | jq '.benchmarks[].stats.median'
  # Assert: All values < 500 (or <200 for GET)
  ```

  **Evidence to Capture**:
  - [ ] Benchmark results output
  - [ ] benchmark_results.json file
  - [ ] Median time values

  **Commit**: YES
  - Message: `test(perf): add API response time benchmarks`
  - Files: backend/tests/performance/test_api_benchmark.py
  - Pre-commit: `pytest --benchmark-only backend/tests/performance/test_api_benchmark.py -v`

---

- [ ] 22. Backend Performance Tests - Concurrent Load Test

  **What to do**:
  - Create `backend/tests/performance/load_test.py` (Locust file)
  - Configure 10 concurrent users (spawn rate 10/sec)
  - Each user makes 100 requests to key endpoints
  - Endpoints: GET /api/v1/alerts/, GET /api/v1/alerts/{id}/, POST /api/v1/alerts/
  - Run for 1 minute total
  - Verify 95%+ success rate
  - Verify average response time <1000ms
  - Verify no errors (500s, timeouts)

  **Must NOT do**:
  - NO: Run high load tests (100+ users) - this is basic load test only
  - NO: Run long-duration tests (>5min) - keep it short
  - NO: Test all endpoints (focus on key endpoints)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: Locust configuration requires understanding
  - **Skills**: `[]`
    - No specialized skills needed - Locust is well-documented

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (after Task 21)
  - **Blocks**: Task 23 (CI/CD)
  - **Blocked By**: Task 21 (benchmark setup), Tasks 2-10 (backend tests)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - No existing load tests - create fresh

  **API/Type References** (contracts to implement against):
  - `backend/alerts/urls.py` - URL routing for load test targets

  **Test References** (testing patterns to follow):
  - Locust docs: https://docs.locust.io/en/stable/ - Locust configuration

  **Documentation References** (specs and requirements):
  - User requirements: "10 concurrent users, 100 requests each"

  **External References** (libraries and frameworks):
  - Locust docs: https://docs.locust.io/en/stable/writing-a-locustfile.html - Locustfile syntax
  - Locust examples: https://github.com/locustio/locust/tree/master/examples - Example files

  **WHY Each Reference Matters**:
  - URL routing for endpoint targets
  - Locust docs for syntax and configuration

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] load_test.py created in backend/tests/performance/
  - [ ] Locustfile configures 10 concurrent users
  - [ ] Locustfile spawns 10 users/sec
  - [ ] Each user makes 100 requests
  - [ ] Locustfile tests 3 key endpoints
  - [ ] Load test runs for 1 minute
  - [ ] `locust -f load_test.py --headless -u 10 -r 10 -t 1m` → Completes with 95%+ success rate
  - [ ] Average response time <1000ms
  - [ ] No errors (0 failures, 0 timeouts)

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For Load Tests** (using Bash):
  ```bash
  # Agent runs:
  cd backend && locust -f tests/performance/load_test.py --headless -u 10 -r 10 -t 1m --csv=load_test_results
  # Assert: Completion without errors
  # Assert: 95%+ success rate (check load_test_results_stats.csv)
  # Assert: Average response time <1000ms (check load_test_results_stats_history.csv)

  cat load_test_results_stats.csv | grep 'Aggregated'
  # Assert: Failure count = 0
  # Assert: 95% of requests successful
  ```

  **Evidence to Capture**:
  - [ ] Locust output summary
  - [ ] load_test_results_stats.csv file
  - [ ] Failure count and success rate

  **Commit**: YES
  - Message: `test(perf): add concurrent load test (10 users)`
  - Files: backend/tests/performance/load_test.py
  - Pre-commit: `locust -f backend/tests/performance/load_test.py --headless -u 10 -r 10 -t 30s`

---

- [ ] 23. GitHub Actions Workflow Setup

  **What to do**:
  - Create `.github/workflows/test.yml` workflow file
  - Trigger: push and pull_request to main branch
  - Steps:
    1. Checkout code
    2. Setup Python 3.10
    3. Install backend dependencies
    4. Run backend tests with coverage (`pytest --cov`)
    5. Setup Node.js 18
    6. Install frontend dependencies
    7. Install Playwright browsers
    8. Run frontend E2E tests (`npx playwright test`)
    9. Run performance benchmarks (`pytest --benchmark-only`)
    10. Run load test (`locust --headless -u 10 -t 30s`)
  - Upload coverage reports as artifacts
  - Block merge if any test fails
  - Configure timeout (e.g., 30 minutes total)

  **Must NOT do**:
  - NO: Setup deployment steps (only testing)
  - NO: Setup staging environment (use local test DB)
  - NO: Create separate workflows (single workflow for all tests)
  - NO: Add external integrations (Slack, email notifications)

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `unspecified-high`
    - Reason: GitHub Actions requires workflow syntax knowledge
  - **Skills**: `["git-master"]`
    - `git-master`: GitHub Actions integration best practices
  - **Skills Evaluated but Omitted**:
    - `frontend-ui-ux`: Not needed - this is CI/CD infrastructure

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Wave 3 (after Tasks 21-22)
  - **Blocks**: None (final task)
  - **Blocked By**: Tasks 0.1-0.3 (setup), 2-20 (tests), 21-22 (performance)

  **References** (CRITICAL - Be Exhaustive):

  **Pattern References** (existing code to follow):
  - No existing GitHub Actions - create fresh

  **API/Type References** (contracts to implement against):
  - `backend/pytest.ini` - Test configuration
  - `frontend/playwright.config.ts` - E2E test configuration

  **Test References** (testing patterns to follow):
  - GitHub Actions docs: https://docs.github.com/en/actions/writing-workflows - Workflow syntax
  - pytest-django docs: CI/CD integration

  **Documentation References** (specs and requirements):
  - User requirements: "GitHub Actions CI/CD integration"

  **External References** (libraries and frameworks):
  - GitHub Actions marketplace: https://github.com/marketplace?type=actions - Action examples
  - Python setup action: https://github.com/actions/setup-python
  - Node.js setup action: https://github.com/actions/setup-node

  **WHY Each Reference Matters**:
  - Test configuration for CI test commands
  - GitHub Actions docs for workflow syntax
  - Setup actions for environment configuration

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] .github/workflows/test.yml created
  - [ ] Workflow triggers on push and pull_request
  - [ ] Workflow runs backend tests with coverage
  - [ ] Workflow runs frontend E2E tests
  - [ ] Workflow runs performance benchmarks
  - [ ] Workflow runs load test (short 30s run)
  - [ ] Coverage reports uploaded as artifacts
  - [ ] Push to GitHub → workflow runs automatically
  - [ ] PR → workflow runs and shows check status
  - [ ] Failing test blocks merge (check fails)

  **Automated Verification (ALWAYS include, choose by deliverable type)**:

  **For CI/CD Setup** (using Bash + GitHub CLI):
  ```bash
  # Agent verifies workflow syntax:
  yamllint .github/workflows/test.yml
  # Assert: No YAML syntax errors

  # Agent verifies workflow exists:
  ls -la .github/workflows/test.yml
  # Assert: File exists

  # Agent commits and pushes (this will trigger workflow):
  git add .github/workflows/test.yml
  git commit -m "test(ci): add GitHub Actions workflow"
  git push origin main
  # Note: This will trigger actual workflow run on GitHub

  # Agent monitors workflow (via gh CLI):
  gh run list --limit 1
  # Assert: Workflow shows "queued" or "in_progress"

  # Agent waits for workflow completion:
  gh run watch
  # Assert: Workflow completes with "success" status
  # Assert: All tests pass (backend, E2E, performance)
  # Assert: Coverage reports uploaded
  ```

  **Evidence to Capture**:
  - [ ] YAML syntax check output
  - [ ] GitHub workflow run status (`gh run list`)
  - [ ] Workflow logs (test results)
  - [ ] Coverage report artifacts

  **Commit**: YES
  - Message: `ci(github): add test workflow (backend, E2E, performance)`
  - Files: .github/workflows/test.yml
  - Pre-commit: `yamllint .github/workflows/test.yml`

---

- [ ] 24. Final Verification - Test Suite End-to-End

  **What to do**:
  - Run complete test suite locally:
    - `pytest backend/ --cov --cov-fail-under=80` - backend tests with coverage
    - `cd frontend && npx playwright test` - E2E tests
    - `pytest backend/tests/performance/ --benchmark-only` - performance benchmarks
    - `locust -f backend/tests/performance/load_test.py --headless -u 10 -t 30s` - load test
  - Verify all tests pass
  - Verify coverage >=80%
  - Verify performance benchmarks meet thresholds
  - Verify load test has 95%+ success rate
  - Document test execution results

  **Must NOT do**:
  - NO: Modify test code (this is verification only)
  - NO: Skip any tests (run all)
  - NO: Mark tests as expected failure

  **Recommended Agent Profile**:
  > Select category + skills based on task domain. Justify each choice.
  - **Category**: `quick`
    - Reason: Simple verification task
  - **Skills**: `[]`
    - No specialized skills needed

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential (final verification)
  - **Blocks**: None (final task)
  - **Blocked By**: All previous tasks (0.1-23)

  **References** (CRITICAL - Be Exhaustive):

  All previous test files and configurations.

  **Acceptance Criteria**:

  **If TDD (tests enabled)**:
  - [ ] `pytest backend/ --cov --cov-fail-under=80 -v` → All tests PASS, coverage >=80%
  - [ ] `cd frontend && npx playwright test` → All 6 E2E tests PASS
  - [ ] `pytest backend/tests/performance/ --benchmark-only` → All benchmarks PASS, times < thresholds
  - [ ] `locust -f backend/tests/performance/load_test.py --headless -u 10 -t 30s` → 95%+ success rate, avg <1000ms
  - [ ] All test results documented (copy outputs to report)

  **Automated Verification**:
  ```bash
  # Backend tests:
  pytest backend/ --cov --cov-fail-under=80 -v --junitxml=backend-results.xml
  # All PASS, coverage >=80%

  # Frontend E2E:
  cd frontend && npx playwright test --reporter=junit
  # All 6 PASS

  # Performance:
  pytest backend/tests/performance/ --benchmark-only --benchmark-json=perf-results.json
  # All PASS

  # Load test:
  locust -f backend/tests/performance/load_test.py --headless -u 10 -r 10 -t 30s --csv=final-load-test
  # 95%+ success rate

  # Generate summary:
  echo "=== Test Suite Summary ==="
  echo "Backend: PASS (coverage >=80%)"
  echo "E2E: PASS (6/6 tests)"
  echo "Performance: PASS (all benchmarks)"
  echo "Load Test: PASS (95%+ success)"
  ```

  **Evidence to Capture**:
  - [ ] Backend test output
  - [ ] Coverage report
  - [ ] E2E test output
  - [ ] Performance benchmark results
  - [ ] Load test statistics
  - [ ] Test suite summary

  **Commit**: NO (final verification, no code changes)
  - Summary document created: TESTING_REPORT.md

---

## Commit Strategy

| After Task | Message | Files | Verification |
|------------|---------|-------|--------------|
| 0.1-0.3 | `feat(test): setup test infrastructure (pytest, playwright, performance)` | pytest.ini, playwright.config.ts, performance/ | pytest --help, npx playwright --help |
| 1 | `test(tests): add core model fixtures` | conftest.py | pytest --fixtures |
| 2 | `test(alerts): add unit tests for AlertViewSet` | alerts/tests/test_views.py | pytest alerts/tests/test_views.py -v |
| 3 | `test(alerts): add unit tests for webhook views` | alerts/tests/test_webhooks.py | pytest alerts/tests/test_webhooks.py -v |
| 4 | `test(ai): add unit tests for AI analysis views` | ai_analysis/tests/test_views.py | pytest ai_analysis/tests/test_views.py -v |
| 5 | `test(integrations): add unit tests for integration views` | integrations/tests/test_views.py | pytest integrations/tests/test_views.py -v |
| 6-10 | `test(alerts): add unit tests for models, serializers, normalizers` | test_models.py, test_serializers.py (extend test_normalizer.py) | pytest -v |
| 11-14 | `test(alerts): add integration tests` | test_integration.py | pytest test_integration.py -v |
| 15 | `test(e2e): add Dashboard page E2E test` | e2e/dashboard.spec.ts | npx playwright test dashboard.spec.ts |
| 16 | `test(e2e): add Alert List page E2E test` | e2e/alert-list.spec.ts | npx playwright test alert-list.spec.ts |
| 17 | `test(e2e): add Alert Detail page E2E test` | e2e/alert-detail.spec.ts | npx playwright test alert-detail.spec.ts |
| 18 | `test(e2e): add Integration page E2E test` | e2e/integration.spec.ts | npx playwright test integration.spec.ts |
| 19 | `test(e2e): add Analytics page E2E test` | e2e/analytics.spec.ts | npx playwright test analytics.spec.ts |
| 20 | `test(e2e): add Settings page E2E test` | e2e/settings.spec.ts | npx playwright test settings.spec.ts |
| 21 | `test(perf): add API response time benchmarks` | tests/performance/test_api_benchmark.py | pytest --benchmark-only |
| 22 | `test(perf): add concurrent load test (10 users)` | tests/performance/load_test.py | locust --headless -u 10 -t 30s |
| 23 | `ci(github): add test workflow` | .github/workflows/test.yml | yamllint + gh run list |
| 24 | `docs(test): add test execution report` | TESTING_REPORT.md | Manual verification |

---

## Success Criteria

### Verification Commands
```bash
# Backend tests with coverage
pytest backend/ --cov --cov-fail-under=80 -v

# Frontend E2E tests
cd frontend && npx playwright test --headed=false --project=chromium

# Performance benchmarks
pytest backend/tests/performance/ --benchmark-only

# Load test
locust -f backend/tests/performance/load_test.py --headless -u 10 -r 10 -t 1m

# GitHub Actions workflow
gh run list --limit 5
```

### Final Checklist
- [ ] All 24 backend API endpoints have at least 1 test
- [ ] All 6 frontend pages have E2E test
- [ ] Backend test coverage >=80%
- [ ] All E2E tests pass (0 failures)
- [ ] API response time benchmarks: GET <200ms, POST <500ms
- [ ] Load test: 10 concurrent users, 95%+ success rate, avg <1000ms
- [ ] GitHub Actions workflow runs automatically on push/PR
- [ ] Test suite completes in <10 minutes
- [ ] TESTING_REPORT.md documents execution results
- [ ] README.md includes "Running Tests" section

### Coverage Targets
- **Backend**: >=80% line coverage (alerts, ai_analysis, integrations)
- **Frontend**: E2E covers all 6 pages (happy path)
- **API**: 100% of 24 endpoints have tests
- **Performance**: All key endpoints benchmarked

### Performance Baselines
- **GET /api/v1/alerts/**: <200ms median
- **GET /api/v1/alerts/{id}/**: <200ms median
- **POST /api/v1/alerts/**: <500ms median
- **POST /api/v1/alerts/{id}/acknowledge/**: <500ms median
- **GET /api/v1/alerts/stats/**: <200ms median
- **Load test**: 10 users, 100 requests each, 95%+ success rate

---

## Appendix

### Test File Structure

```
backend/
├── pytest.ini
├── conftest.py (global fixtures)
├── alerts/
│   └── tests/
│       ├── test_normalizer.py (existing, extend)
│       ├── test_views.py (new)
│       ├── test_models.py (new)
│       ├── test_serializers.py (new)
│       └── test_integration.py (new)
├── ai_analysis/
│   └── tests/
│       ├── test_ai_analysis.py (existing)
│       └── test_views.py (new)
├── integrations/
│   └── tests/
│       ├── test_clients.py (existing)
│       └── test_views.py (new)
└── tests/
    └── performance/
        ├── conftest.py (new)
        ├── test_api_benchmark.py (new)
        └── load_test.py (new)

frontend/
├── playwright.config.ts (new)
├── e2e/
│   ├── dashboard.spec.ts (new)
│   ├── alert-list.spec.ts (new)
│   ├── alert-detail.spec.ts (new)
│   ├── integration.spec.ts (new)
│   ├── analytics.spec.ts (new)
│   └── settings.spec.ts (new)
└── package.json (update)

.github/
└── workflows/
    └── test.yml (new)
```

### Estimated Timeline

- **Wave 1 (Setup)**: 30-45 minutes
- **Wave 2 (Tests)**: 3-4 hours (parallelizable)
- **Wave 3 (Performance + CI/CD)**: 1-2 hours
- **Total**: 5-7 hours

### Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| E2E tests are flaky | Use retry-on-failure, stable locators |
| Performance tests vary between runs | Run multiple rounds, use median |
| CI/CD timeout on slow tests | Configure generous timeouts (30min) |
| Test data cleanup issues | Use Django test database transactions |
| External dependencies (AI service) | Mock all external API calls |

---

**Plan saved to**: `.sisyphus/plans/functional-test-plan.md`
**Draft location**: `.sisyphus/drafts/functional-test-plan.md`
