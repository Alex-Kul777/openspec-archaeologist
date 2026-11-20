"""A2A (Agent-to-Agent) exchange between SpecAuthor and Validator (ADR-006).

A minimal, transport-free implementation of the A2A task lifecycle
(``submitted → working → input-required → completed``) with structured
message envelopes, so the protocol is explicit and inspectable without
standing up a network server. ``send``/``stream`` semantics are emulated
in-process; swapping in ``python_a2a`` over HTTP is a drop-in later.

Course criterion 4: ≥2 agents + a protocol.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Literal

TaskState = Literal["submitted", "working", "input-required", "completed", "failed"]


@dataclass
class A2AMessage:
    """One protocol message between two agents."""

    sender: str
    receiver: str
    performative: str          # request | inform | critique | revise | done
    task_id: str
    state: TaskState
    payload: dict = field(default_factory=dict)
    ts: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "performative": self.performative,
            "taskId": self.task_id,
            "state": self.state,
            "payload": self.payload,
            "ts": self.ts,
        }


class A2ATask:
    """A task that flows between two agents, tracking its lifecycle history."""

    def __init__(self, initiator: str, responder: str) -> None:
        self.id = uuid.uuid4().hex[:12]
        self.initiator = initiator
        self.responder = responder
        self.state: TaskState = "submitted"
        self.history: list[A2AMessage] = []

    def send(self, performative: str, payload: dict, *, state: TaskState | None = None) -> A2AMessage:
        """Append a message to the task and advance its state."""
        if state:
            self.state = state
        msg = A2AMessage(
            sender=self.initiator,
            receiver=self.responder,
            performative=performative,
            task_id=self.id,
            state=self.state,
            payload=payload,
        )
        self.history.append(msg)
        return msg

    def reply(self, performative: str, payload: dict, *, state: TaskState | None = None) -> A2AMessage:
        """Append a reply from the responder to the initiator."""
        if state:
            self.state = state
        msg = A2AMessage(
            sender=self.responder,
            receiver=self.initiator,
            performative=performative,
            task_id=self.id,
            state=self.state,
            payload=payload,
        )
        self.history.append(msg)
        return msg

    def transcript(self) -> list[dict]:
        return [m.to_dict() for m in self.history]
