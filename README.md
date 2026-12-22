# Cityflo route review MCP server

This is a small, dependency-free MCP server over the supplied GPS export. It answers Priya's route lateness question with a route verdict, a worst-three ranking, daily evidence, and trip-level drilldown. The agent exercised the server through `mcp_client.py` over the MCP stdio JSON-RPC protocol; the decision and sensitivity analysis are in `DECISION.md`.

The agent first used the standalone MCP client through a shell command. A later **ephemeral native Codex CLI agent** also called `review_routes` and `trip_evidence` successfully with per-invocation MCP configuration. It reported R-26, R-33, R-27; zero explicit 4xx rows; 188 proxy revisions; and T1-01701 at 0 minutes late under the revised runtime. No persistent MCP registration was installed. The server speaks the `2024-11-05` handshake protocol over newline-delimited stdio JSON-RPC; compatibility beyond the tested Codex CLI version is not established.

To install a persistent native Codex registration for a future session, substitute the absolute path to your checkout and run `codex mcp add cityflo-route-review -- python "<absolute-path-to-repo>\\mcp_server.py"`, then restart Codex. This optional step was not performed for the take-home run.

## Run

Python 3.10 or newer is sufficient. The supplied bundle is included. From this directory, use PowerShell:

```powershell
python mcp_client.py review_routes
python mcp_client.py route_evidence --arguments '{"route":"R-35","limit":200}'
python mcp_client.py trip_evidence --arguments '{"trip_id":"T1-02864"}'
python -m unittest discover -s . -p test_server.py -v
```

The first command should report **R-26, R-33, R-27** as the ranked top three; only R-26 and R-33 are flagged late. The second shows R-35's seven daily medians and trip records so you can inspect its Wednesday surge. The third shows why a `+00:00` device stamp is adjusted to IST. The final command runs the protocol and decision checks. To compare the literal REC-114 interpretation or a Friday-only cutoff:

```powershell
python mcp_client.py review_routes --arguments '{"rec_mode":"strict"}'
python mcp_client.py review_routes --arguments '{"as_of":"2026-08-07"}'
```

An MCP-capable client can launch `python mcp_server.py` as a stdio server. It advertises `review_routes`, `route_evidence`, and `trip_evidence`. Set `CITYFLO_DATA_DIR` to a directory containing `trips.csv` and `schedule_v2.csv` to use a fresh slice. Pass `as_of` (inclusive local departure date), `rec_mode` (`route_proxy` or `strict`), and `grace_min` to `review_routes` for sensitivity checks. The default review date is 2026-08-09, the last date in the supplied file. A route is late when its score is at least the grace threshold.

For a fresh slice, **set `as_of` to that slice's review date**; the default remains fixed at 2026-08-09. The `rec114` field in `review_routes` reports explicit 4xx matches, schedule-route rows, revised rows, and schedule-route rows without provable vehicle identity. It warns when that identity gap remains. A fresh slice with two-digit `vehicle_series` values still needs an external vehicle-class mapping to apply REC-114 literally. The current data contains no such mapping.

The test suite includes a small **synthetic** later-date fixture to check the data-directory override and privacy filtering. It is not Cityflo's live debrief slice; no such slice was supplied with this assignment.

The repository includes the [source bundle](https://careers.cityflo.com/takehomes/ai-engineer/): `BRIEF.md`, `HANDOFF.md`, `DATA_GUIDE.md`, and the three files under `data/`. `download_data.py` can refresh the two CSV inputs from Cityflo's public URL if needed. The server reads only `trips.csv` and `schedule_v2.csv`; it never reads rider contact data or emits raw ops chatter. Tool outputs contain only trip and route identifiers, schedule fields, status codes, and aggregate statistics.

## Calculation

Arrival wall-clock time is converted to India Standard Time using `tz_offset`. A trip's lateness is actual runtime minus the applicable planned runtime. Unparseable timestamps and actual runtimes outside 10–180 minutes are excluded with counts. For every route and day, take the median trip lateness; take the median of those daily medians for the weekly score. This keeps a single surge from deciding a whole week's recurring route performance. The `rec_mode` switch exposes the REC-114 identification gap: `strict` applies the revised schedule only to explicit 4xx records, whereas `route_proxy` applies it to routes in `schedule_v2.csv` from their effective dates. See `DECISION.md` for the chosen call and its costs.

There is no external service, API token, or LLM in the server. Judgment remains in the decision record; computation is deterministic.
