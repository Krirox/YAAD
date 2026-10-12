"""Evon is not called from this build yet.

Evon v3.3 is open weights, not a route on the student API, and a laptop will
not serve it. When the weights are available, this function should return the
same shape as yaad.search.search_memory, with engine set to "evon". Until
then the app uses the local ranker and says so.
"""

from __future__ import annotations


class EvonNotReady(RuntimeError):
    pass


def search_with_evon(transcript: str) -> dict:
    raise EvonNotReady(
        "Evon v3.3 weights are not loaded. The screen is using the local ranker, and it is not labelled Evon."
    )
