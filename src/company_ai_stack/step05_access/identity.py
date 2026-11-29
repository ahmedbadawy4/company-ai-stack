"""Step 5, part 1: who is asking.

In a company the person signs in with the company's identity provider (OAuth 2.0 and
OpenID Connect) and the assistant receives a token. Checking the token's signature is
the job of a library and happens before any code here. What is left is claims.
"""

from __future__ import annotations

from ..core import Identity


def identity_from_claims(claims: dict[str, object]) -> Identity:
    """`sub` is the user id, `name` the display name, `groups` the roles."""
    groups = claims.get("groups", [])
    roles = (
        frozenset(str(group) for group in groups)
        if isinstance(groups, list)
        else frozenset()
    )
    return Identity(str(claims["sub"]), str(claims.get("name", claims["sub"])), roles)


# Three people to try the assistant with.
SAMPLE_USERS = {
    "ivy": Identity("u-ivy", "Ivy Intern", frozenset({"intern"})),
    "eve": Identity("u-eve", "Eve Engineer", frozenset({"employee"})),
    "hana": Identity("u-hana", "Hana HR", frozenset({"employee", "hr"})),
}
