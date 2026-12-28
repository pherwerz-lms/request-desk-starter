# Request desk: starter for AI engineering 5

An owner types "set up a shop for me". A small model on your own computer names the action, and code does the rest: needs, order, questions, and a limit below which no plan is shown. Shopdesk, the product in this example, is invented.

```text
uv run pytest                                                                    # 12 tests, no model needed
docker compose -f compose.yaml -f compose.open.yaml up -d --wait model           # the model server, open to this computer
docker compose exec model ollama pull qwen3:4b-instruct-2507-q4_K_M              # 2.5 GB
uv run python -m desk.ask "set up a shop for me"
docker compose up -d --wait                                                      # closed: only the product reaches the model
docker compose down                                                              # stop; the model stays in its volume
```

| Folder or file | What is in it |
| --- | --- |
| `shopdesk/` | The product: the catalogue of 12 parts, the plan, the workspace |
| `desk/` | The request desk |
| `cases/` | 40 requests with the right answers, 20 more for work on the prompt, and the workspaces |
| `runs/` | Saved replies of seven models, measured on 2026-12-28 |
| `settings.py` | The model, the limit, the time limit and the length of the queue |
| `compose.yaml`, `compose.open.yaml` | The closed set-up, and the addition that opens it to your own computer |

| Program | What it does |
| --- | --- |
| `desk.ask` | One request, with the reply, the check and the plan |
| `desk.run` | All requests through a model, and every reply saved |
| `desk.compare` | Two saved runs, request by request |
| `desk.limit` | What each limit would have done with a saved run |
| `desk.load` | Several people at once |
| `desk.window` | Does the start of a long conversation still arrive? |
| `desk.decide` | The same requests through a decision model |
| `desk.inside` | Can the model server be reached from here? |
| `desk.serve` | The small web server of the product |

You need Python 3.13 with `uv`, Docker with Compose (5 GB of memory for the model server), and about 15 GB of free disk space. No graphics card, no account and no key.

The replies and times in `runs/` are real. They were measured with Ollama 0.40.26 on one computer without a graphics card, with four processor cores. Yours will differ.

## Licence

The code, the requests and the saved runs in this repository are under the MIT licence: see `LICENSE`. The models are not part of it. Each has its own licence, which `ollama show` prints.
