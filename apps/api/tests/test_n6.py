"""N6 - workspace history reset isolation (UC-07, SL-06).

Blocked: the ``/workspaces/{wsId}/history/reset`` endpoint does not exist yet (SL-06 is
``not_started``). The marker is registered now so ``trace:check`` can see the deferred
requirement; ``pytest -m nfr`` reports it as a skip with the blocker reason.
"""

import pytest

pytestmark = [
    pytest.mark.nfr("N6"),
    pytest.mark.skip(reason="blocked_by: SL-06 (history/reset not implemented)"),
]


def test_n6_history_reset_isolated_per_workspace() -> None:
    """Reset within one workspace must never touch rows of another workspace."""
    raise AssertionError("unreachable: test is skipped until SL-06 lands")
