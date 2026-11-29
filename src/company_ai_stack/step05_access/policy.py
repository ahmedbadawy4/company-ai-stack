"""Step 5, part 2: role-based access control (RBAC) in one table."""

from __future__ import annotations

from ..core import AccessDenied, Identity

# Permission -> the roles that have it. Interns cannot post to channels. Only HR
# reads salaries. Your turn: let an employee read their own salary (a rule that
# depends on the data, not only the role).
COMPANY_RULES: dict[str, frozenset[str]] = {
    "leave:create": frozenset({"intern", "employee", "hr"}),
    "ticket:create": frozenset({"intern", "employee", "hr"}),
    "message:post": frozenset({"employee", "hr"}),
    "salary:read": frozenset({"hr"}),
}


class Policy:
    def __init__(self, rules: dict[str, frozenset[str]] = COMPANY_RULES) -> None:
        self.rules = rules

    def allows(self, identity: Identity, permission: str) -> bool:
        return bool(identity.roles & self.rules.get(permission, frozenset()))

    def authorize(self, identity: Identity, permission: str) -> None:
        if not self.allows(identity, permission):
            raise AccessDenied(permission)

    def audiences(self, identity: Identity) -> set[str]:
        """Which documents the person may read: the open ones and one per role."""
        return {"all", *identity.roles}
