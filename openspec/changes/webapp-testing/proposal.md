# Proposal: Webapp Testing (E2E Browser Automation)

## Intent

Verify the entire SIGESAT application works end-to-end through real browser automation. Previous attempts failed at login (form submits but stays on login page), indicating a potential CSRF, session, or form-handling bug. This change diagnoses and fixes the login issue, then systematically tests all modules producing visual proof (screenshots) and a bug report.

## Scope

### In Scope
- Diagnose and fix the login flow issue (CSRF token, session cookie, or form submission)
- Browser automation test: login → dashboard → clientes → encuestas → captura → reportes
- Screenshot capture at each module step as visual proof
- Bug report documenting any issues found during testing

### Out of Scope
- Unit/integration tests (covered by `testing-infra` spec separately)
- Performance/load testing
- Security penetration testing
- Mobile/responsive testing

## Capabilities

### New Capabilities
- `browser-e2e-testing`: End-to-end browser automation testing workflow using agent-browser, covering login fix, module traversal, screenshot capture, and bug reporting

### Modified Capabilities
- `user-auth`: Login flow may need fixes (CSRF, session, or form handling) to support browser automation
- `testing-infra`: Extends testing scope to include browser-based E2E validation alongside existing pytest smoke tests

## Approach

1. **Diagnose login**: Use agent-browser to inspect the login form, check CSRF token presence, session cookie behavior, and form submission. Fix root cause in Flask auth routes or templates.
2. **Test each module**: Navigate through dashboard, clientes CRUD, encuestas management, captura flow, and reportes generation using browser automation.
3. **Capture proof**: Take screenshots at each step proving successful navigation and functionality.
4. **Report bugs**: Document any issues found with screenshots, reproduction steps, and severity.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/auth/routes.py` | Modified | Fix login form handling if CSRF/session issue found |
| `app/auth/templates/auth/login.html` | Modified | Fix form action/CSRF token if needed |
| `app/config.py` | Modified | May need `WTF_CSRF_ENABLED` adjustment for testing |
| `openspec/changes/webapp-testing/` | New | Proposal, specs, and test artifacts |
| `tests/e2e/` | New | Browser automation test scripts (if applicable) |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Login fix requires deeper Flask-WTF/CSRF changes | Medium | Inspect form HTML, check token generation, compare with spec |
| Browser automation tool unavailable or limited | Low | Use agent-browser skill; fallback to Playwright scripts |
| Database state inconsistent for testing | Low | Re-seed database before testing with `flask seed` |
| Tests pass locally but fail in different environment | Medium | Document exact environment and seed state used |

## Rollback Plan

1. Revert any code changes to auth routes/templates using git checkout
2. Remove new test files/directories created under `tests/e2e/`
3. Restore original `config.py` if CSRF settings were modified
4. The proposal and spec artifacts in `openspec/changes/webapp-testing/` can remain as documentation

## Dependencies

- SIGESAT server running on http://localhost:5001
- Database seeded with admin user (admin/admin123)
- agent-browser skill available for browser automation
- Flask-WTF CSRF configuration accessible for debugging

## Success Criteria

- [ ] Login succeeds via browser automation with admin/admin123 credentials
- [ ] Dashboard loads and displays navigation menu
- [ ] Clientes module: can list, filter, create, edit, and delete a client
- [ ] Encuestas module: can list, create, and cancel a survey
- [ ] Captura module: can answer a survey (ratings + qualitative + auto-averages)
- [ ] Reportes module: can view consolidated reports with charts
- [ ] Screenshots captured for each module step
- [ ] Bug report produced (even if empty — "no bugs found" is valid)
