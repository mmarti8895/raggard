"""Single-process, sequential approval/read comparison. No provider or tool imports."""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import TypedDict


@dataclass(frozen=True)
class Binding:
    tenant: str
    node: str
    run: str
    workflow: str
    version: str
    policy: str
    digest: str
    reviewer: str

    def canonical(self) -> str:
        return json.dumps(asdict(self), sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class Receipt:
    key: str
    status: str
    evidence: str | None


@dataclass
class Root:
    calls: int


@dataclass
class Broker:
    """One child capability. Siblings share a root. The controller owns current policy."""

    current: Binding | None
    root: Root
    calls: int
    read: Callable[[Binding], str]
    record: Callable[[Receipt], None]
    now: int = 0
    expires: int = 10
    cancelled: bool = False
    started: bool = field(default=False, init=False)

    def allowed(self, pinned: Binding) -> bool:
        return self.current == pinned and not self.cancelled and self.now < self.expires

    def dispatch(self, pinned: Binding) -> tuple[str, str | None]:
        if not self.allowed(pinned):
            return "denied", None
        if self.root.calls < 1 or self.calls < 1:
            return "budget_exhausted", None
        self.root.calls -= 1
        self.calls -= 1
        evidence = self.read(pinned)
        if not self.allowed(pinned):
            return "denied", None
        return "complete", evidence


Resume = Callable[[bool], tuple[str, str | None]]


def narrow(pinned: Binding, broker: Broker) -> Resume:
    def finish(approved: bool) -> tuple[str, str | None]:
        if approved:
            return broker.dispatch(pinned)
        return "denied", None

    return finish


class State(TypedDict):
    proposal: str
    approved: bool
    status: str
    evidence: str | None


def langgraph(pinned: Binding, broker: Broker) -> Resume:
    """Separate in-memory saver per child. Only the reviewed WSL lab imports it."""
    from langchain_core.runnables import RunnableConfig
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import Command, interrupt

    def review(state: State):
        return {"approved": interrupt(state["proposal"])}

    def route(state: State):
        return "read" if state["approved"] else END

    def read(state: State):
        assert state["proposal"] == pinned.canonical()
        status, evidence = broker.dispatch(pinned)
        return {"status": status, "evidence": evidence}

    graph = StateGraph(State, input_schema=State, output_schema=State)
    graph.add_node("review", review)
    graph.add_node("read", read)
    graph.add_edge(START, "review")
    graph.add_conditional_edges("review", route)
    graph.add_edge("read", END)
    app = graph.compile(checkpointer=InMemorySaver())
    config: RunnableConfig = {
        "configurable": {"thread_id": pinned.run},
        "recursion_limit": 4,
    }
    initial = State(
        proposal=pinned.canonical(), approved=False, status="denied", evidence=None
    )
    app.invoke(initial, config)
    pause = app.get_state(config)
    assert pause.next == ("review",)
    assert pause.tasks[0].interrupts[0].value == pinned.canonical()

    def finish(approved: bool) -> tuple[str, str | None]:
        app.invoke(Command(resume=approved), config)
        result = app.get_state(config)
        assert not result.next
        return result.values["status"], result.values["evidence"]

    return finish


class Pending:
    """A controller holds one paused run. The current reviewer comes from the host."""

    def __init__(self, engine: Callable[[Binding, Broker], Resume], broker: Broker):
        if broker.current is None:
            raise PermissionError("Missing grant")
        if broker.started:
            raise ValueError("This child already has a controller")
        broker.started = True
        self.broker = broker
        self.pinned = broker.current
        self.finish = engine(self.pinned, broker)
        self.decision: tuple[bool, Receipt] | None = None

    def resume(self, actor: str, key: str, approved: bool) -> Receipt | None:
        if actor != self.pinned.reviewer or not self.broker.allowed(self.pinned):
            return None
        if type(approved) is not bool or not key:
            return None
        if self.decision is not None:
            previous, receipt = self.decision
            if (approved, key) != (previous, receipt.key):
                return None
            return receipt
        status, evidence = self.finish(approved)
        result = Receipt(key, status, evidence)
        self.decision = approved, result
        self.broker.record(result)
        return result
