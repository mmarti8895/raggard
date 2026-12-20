"""Local-only contract rehearsal for interrupted synthetic work."""

import unittest
from typing import TypedDict

import httpx2
from fastapi import FastAPI, HTTPException
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, ConfigDict


class Work(TypedDict):
    owner: str
    revision: str
    remaining: int
    released: str


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    accept: bool


class Handoff(unittest.IsolatedAsyncioTestCase):
    async def test_interrupted_work(self):
        grants = {
            owner: "v3"
            for owner in ("alpha", "bravo", "expired", "cancelled", "changed")
        }
        ticks = {owner: 1 for owner in grants}
        charges: list[str] = []

        def reserve(state: Work):
            charges.append(state["owner"])
            return {"remaining": state["remaining"] - 7}

        def review(state: Work):
            accepted = interrupt({"revision": state["revision"]})
            owner = state["owner"]
            authorized = grants.get(owner) == state["revision"] and ticks[owner] < 10
            return {"released": owner if accepted and authorized else ""}

        builder = StateGraph(Work, input_schema=Work, output_schema=Work)
        builder.add_node("reserve", reserve)
        builder.add_node("review", review)
        builder.add_edge(START, "reserve")
        builder.add_edge("reserve", "review")
        builder.add_edge("review", END)
        store = InMemorySaver()
        engine = builder.compile(checkpointer=store)
        runs: dict[str, RunnableConfig] = {
            owner: {"configurable": {"thread_id": "case-" + owner}} for owner in grants
        }
        for owner, config in runs.items():
            await engine.ainvoke(
                Work(owner=owner, revision="v3", remaining=79, released=""),
                config,
            )
            pause = await engine.aget_state(config)
            self.assertEqual(pause.next, ("review",))
            self.assertEqual(pause.values["remaining"], 72)
            self.assertEqual(pause.tasks[0].interrupts[0].value, {"revision": "v3"})

        engine = builder.compile(checkpointer=store)
        application = FastAPI(openapi_url=None)
        current = "alpha"

        @application.post("/decision/{owner}")
        async def decide(owner: str, decision: Decision):
            if owner != current or owner not in runs:
                raise HTTPException(404)
            config = runs[owner]
            if not (await engine.aget_state(config)).next:
                raise HTTPException(409)
            await engine.ainvoke(Command(resume=decision.accept), config)
            state = (await engine.aget_state(config)).values
            return {"released": state["released"], "remaining": state["remaining"]}

        del grants["bravo"]
        grants["changed"] = "v4"
        ticks["expired"] = 10
        transport = httpx2.ASGITransport(app=application)
        async with httpx2.AsyncClient(
            transport=transport, base_url="http://fixture.invalid", timeout=3
        ) as client:

            async def submit(owner, **payload):
                return await client.post("/decision/" + owner, json=payload)

            self.assertEqual((await submit("bravo", accept=True)).status_code, 404)
            self.assertEqual((await submit("alpha", accept="true")).status_code, 422)
            self.assertEqual(
                (await submit("alpha", accept=True, revision="v4")).status_code, 422
            )
            for current in runs:
                response = await submit(current, accept=current != "cancelled")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json(),
                    {
                        "released": "alpha" if current == "alpha" else "",
                        "remaining": 72,
                    },
                    current,
                )
                self.assertEqual((await submit(current, accept=True)).status_code, 409)
            current = "missing"
            self.assertEqual((await submit(current, accept=True)).status_code, 404)
        self.assertCountEqual(charges, list(runs))
        self.assertEqual(len(charges), 5)
