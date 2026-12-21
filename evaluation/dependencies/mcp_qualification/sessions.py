"""Exercise session ownership and closure in the isolated MCP-48 lab."""

import probe


class SessionOwnership(probe.SignedRequests):
    async def close_session(self, token: str, session: str):
        return await self.http.delete(
            "/mcp",
            headers={"authorization": "Bearer " + token, "mcp-session-id": session},
        )

    def assert_denied(self, response):
        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            "alpha-only" not in response.text and "bravo-only" not in response.text
        )

    async def test_session_ownership_and_closure(self):
        async with self.app.router.lifespan_context(self.app):
            tokens = {owner: self.issue(owner) for owner in ("alice", "bob")}
            sessions = {
                owner: await self.start(token) for owner, token in tokens.items()
            }
            self.assertEqual(len(set(sessions.values())), 2)
            cases = [
                ("alice", "bob", "a", "alpha-only"),
                ("bob", "alice", "b", "bravo-only"),
            ]

            for owner, other, source, _ in cases:
                token, session = tokens[other], sessions[owner]
                self.assert_denied(await self.read(token, session, source))
                self.assertFalse(self.dispatches)
                self.assert_denied(await self.close_session(token, session))
                self.assertFalse(self.dispatches)

            expected = []
            for owner, _, source, marker in cases:
                token, session = tokens[owner], sessions[owner]
                response = await self.read(token, session, source)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["result"]["content"][0]["text"], marker
                )
                expected.append((probe.CLIENT, probe.ISSUER, owner))
                self.assertEqual(self.dispatches, expected)

                closed = await self.close_session(token, session)
                self.assertEqual(closed.status_code, 200)
                self.assert_denied(await self.read(token, session, source))
                self.assertEqual(self.dispatches, expected)
