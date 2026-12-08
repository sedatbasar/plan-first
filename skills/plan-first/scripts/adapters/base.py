"""Small transport contract; orchestration owns persistence and review semantics."""
from dataclasses import dataclass, field
from typing import List, Optional, Protocol


@dataclass(frozen=True)
class ReviewResult:
    session_id: Optional[str]
    text: Optional[str]
    success: bool
    reported_models: List[str] = field(default_factory=list)


class ReviewerAdapter(Protocol):
    efforts: frozenset

    def initial_session_id(self) -> Optional[str]: ...
    def command(self, settings: dict, session_id: Optional[str], new: bool) -> List[str]: ...
    def parse(self, raw: str) -> ReviewResult: ...
    def recover_session_id(self, raw: str) -> Optional[str]: ...
