"""Opt-in live smoke tests for the AJU admin authentication API.

Set ADMIN_TEST_PASSWORD in the environment. The default target is localhost.
Password-change checks are disabled unless ADMIN_TEST_ALLOW_PASSWORD_CHANGE=1.
"""
import os
import sys
from urllib.parse import urlparse

import requests

BASE = os.getenv("ADMIN_TEST_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
PASSWORD = os.getenv("ADMIN_TEST_PASSWORD", "")
NEW_PASSWORD = os.getenv("ADMIN_TEST_NEW_PASSWORD", "")
ALLOW_REMOTE = os.getenv("ADMIN_TEST_ALLOW_REMOTE") == "1"
ALLOW_PASSWORD_CHANGE = os.getenv("ADMIN_TEST_ALLOW_PASSWORD_CHANGE") == "1"


def report(label: str, response: requests.Response, expected: int) -> bool:
    passed = response.status_code == expected
    print(f"  {'PASS' if passed else 'FAIL'}  {label} (HTTP {response.status_code})")
    return passed


def run() -> int:
    if not PASSWORD:
        print("Set ADMIN_TEST_PASSWORD to the disposable test account password.")
        return 2

    host = urlparse(BASE).hostname
    if host not in {"localhost", "127.0.0.1", "::1"} and not ALLOW_REMOTE:
        print("Refusing a non-local target. Set ADMIN_TEST_ALLOW_REMOTE=1 only for an approved staging test.")
        return 2

    if ALLOW_PASSWORD_CHANGE and (not NEW_PASSWORD or NEW_PASSWORD == PASSWORD):
        print("Password-change tests require a distinct ADMIN_TEST_NEW_PASSWORD.")
        return 2

    session = requests.Session()
    errors = 0
    token = None

    checks = [
        ("Health check", session.get(f"{BASE}/health", timeout=10), 200),
        ("Unauthenticated /me", session.get(f"{BASE}/api/v1/admin/auth/me", timeout=10), 401),
        (
            "Wrong password rejected",
            session.post(f"{BASE}/api/v1/admin/auth/login", json={"password": "intentionally-wrong-test-value"}, timeout=10),
            401,
        ),
    ]
    for label, response, expected in checks:
        errors += not report(label, response, expected)

    login = session.post(
        f"{BASE}/api/v1/admin/auth/login",
        json={"password": PASSWORD},
        timeout=10,
    )
    if not report("Configured test password login", login, 200):
        return errors + 1
    token = login.json().get("access_token")
    if not token:
        print("  FAIL  Login response did not contain an access token")
        return errors + 1

    headers = {"Authorization": f"Bearer {token}"}
    errors += not report(
        "Authenticated /me",
        session.get(f"{BASE}/api/v1/admin/auth/me", headers=headers, timeout=10),
        200,
    )
    errors += not report(
        "Forged token rejected",
        session.get(
            f"{BASE}/api/v1/admin/auth/me",
            headers={"Authorization": "Bearer forged.jwt.token"},
            timeout=10,
        ),
        401,
    )

    if ALLOW_PASSWORD_CHANGE:
        changed = False
        try:
            change = session.post(
                f"{BASE}/api/v1/admin/auth/password",
                headers=headers,
                json={"current_password": PASSWORD, "new_password": NEW_PASSWORD},
                timeout=10,
            )
            if report("Password change", change, 200):
                changed = True
                errors += not report(
                    "Old token invalidated",
                    session.get(f"{BASE}/api/v1/admin/auth/me", headers=headers, timeout=10),
                    401,
                )
                errors += not report(
                    "Old password rejected",
                    session.post(
                        f"{BASE}/api/v1/admin/auth/login",
                        json={"password": PASSWORD},
                        timeout=10,
                    ),
                    401,
                )
                new_login = session.post(
                    f"{BASE}/api/v1/admin/auth/login",
                    json={"password": NEW_PASSWORD},
                    timeout=10,
                )
                if report("New password login", new_login, 200):
                    new_token = new_login.json().get("access_token")
                    if new_token:
                        errors += not report(
                            "Logout",
                            session.post(
                                f"{BASE}/api/v1/admin/auth/logout",
                                headers={"Authorization": f"Bearer {new_token}"},
                                timeout=10,
                            ),
                            200,
                        )
        finally:
            if changed:
                restore_login = session.post(
                    f"{BASE}/api/v1/admin/auth/login",
                    json={"password": NEW_PASSWORD},
                    timeout=10,
                )
                if restore_login.status_code == 200:
                    restore_token = restore_login.json().get("access_token")
                    restored = session.post(
                        f"{BASE}/api/v1/admin/auth/password",
                        headers={"Authorization": f"Bearer {restore_token}"},
                        json={"current_password": NEW_PASSWORD, "new_password": PASSWORD},
                        timeout=10,
                    )
                    if restored.status_code == 200:
                        print("  PASS  Original test password restored")
                    else:
                        print("  WARNING  Could not restore the test password; operator action is required.")
                        errors += 1
                else:
                    print("  WARNING  Could not log in to restore the test password; operator action is required.")
                    errors += 1
    else:
        print("  SKIP  Password-change lifecycle (set ADMIN_TEST_ALLOW_PASSWORD_CHANGE=1 to opt in)")

    print(f"\nAdmin auth smoke tests: {errors} failure(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run())
