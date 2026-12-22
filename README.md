# Cityflo route review MCP server

This is a small, dependency-free MCP server over the supplied GPS export. It answers Priya's route lateness question with a route verdict, a worst-three ranking, daily evidence, and trip-level drilldown. The agent exercised the server through `mcp_client.py` over the MCP stdio JSON-RPC protocol; the decision and sensitivity analysis are in `DECISION.md`.

## Run

Python 3.10 or newer is sufficient. Fetch the public input files from [Cityflo's bundle](https://careers.cityflo.com/takehomes/ai-engineer/) once, then run the client from this directory:

```sh
python download_data.py
python mcp_client.py review_routes
python mcp_client.py route_evidence --arguments '{"route":"R-35","limit":200}'
python mcp_client.py trip_evidence --arguments '{"trip_id":"T1-02864"}'
```

An MCP-capable client can launch `python mcp_server.py` as a stdio server. It advertises `review_routes`, `route_evidence`, and `trip_evidence`. Set `CITYFLO_DATA_DIR` to a directory containing `trips.csv` and `schedule_v2.csv` to use a fresh slice. Pass `as_of` (inclusive local departure date), `rec_mode` (`route_proxy` or `strict`), and `grace_min` to `review_routes` for sensitivity checks. The default review date is 2026-08-09, the last date in the supplied file. A route is late when its score is at least the grace threshold.

The raw GPS export, ops log, and handoff documents are not committed to this public repo. The server reads only `trips.csv` and `schedule_v2.csv` from the local `data/` directory. It never reads rider contact data or emits raw ops chatter. Tool outputs contain only trip and route identifiers, schedule fields, status codes, and aggregate statistics.

## Calculation

Arrival wall-clock time is converted to India Standard Time using `tz_offset`. A trip's lateness is actual runtime minus the applicable planned runtime. Unparseable timestamps and actual runtimes outside 10–180 minutes are excluded with counts. For every route and day, take the median trip lateness; take the median of those daily medians for the weekly score. This keeps a single surge from deciding a whole week's recurring route performance. The `rec_mode` switch exposes the REC-114 identification gap: `strict` applies the revised schedule only to explicit 4xx records, whereas `route_proxy` applies it to routes in `schedule_v2.csv` from their effective dates. See `DECISION.md` for the chosen call and its costs.

There is no external service, API token, or LLM in the server. Judgment remains in the decision record; computation is deterministic.
