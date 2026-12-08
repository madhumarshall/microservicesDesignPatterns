# Microservices Architecture and Design Patterns

A terminal and browser Java/Python explorer for 28 common microservice architecture and design patterns.

## Start

Windows:

```powershell
python C:\Agents\microservicesDesignPatterns\runManually.py
```

Git Bash:

```bash
python /c/Agents/microservicesDesignPatterns/runManually.py
```

Ubuntu/WSL:

```bash
python3 /mnt/c/Agents/microservicesDesignPatterns/runManually.py
cd /mnt/c/Agents/microservicesDesignPatterns
./runManually.py
./runManuallyUi.sh
# Permission-safe fallback:
bash ./runManuallyUi.sh
```

Run the dependency-free browser UI (examples are displayed, never executed):

```powershell
python runManuallyUi.py
```

Git Bash/WSL:

```bash
./runManuallyUi.sh
# or explicitly:
python3 runManuallyUi.py
```

Open `http://127.0.0.1:8000/`. The UI exposes all groups and Java/Python snippets with search/filter, details, copy actions, Back/Home navigation, and a Quit action. `--host` and `--port` override the bind address.

## Latest Updates

Choose **Latest Updates** from the terminal or browser, or run:

```bash
python runManually.py --latest
```

The standard-library checker is limited to the official Spring Boot release
feed, official Kubernetes release feed, and Microsoft's microservices
architecture guide. It records a UTC checked-at time, exposes online/fallback
status, and gives a learning-oriented explanation without inventing releases or
features. Failed network/TLS checks use a prior local cache and then packaged
source metadata.

## Groups

1. Decomposition and Routing - 4
2. Service Communication - 4
3. Data and Consistency - 6
4. Resilience and Traffic Control - 6
5. Discovery and Delivery - 4
6. Observability and Security - 4

Examples include Bounded Context, API Gateway, BFF, Strangler Fig, messaging, Pub/Sub, Saga, Transactional Outbox, CQRS, Event Sourcing, Circuit Breaker, Retry, Timeout, Bulkhead, Rate Limiting, Idempotency, Service Discovery, Sidecar, External Config, Blue-Green/Canary, Distributed Tracing, Health Checks, centralized auth, and Cache-Aside.

## What each pattern provides

- Intent
- Problem solved
- Participants/roles
- Interaction flow
- Practical use cases
- Tradeoffs
- Complete Java snippet
- Complete Python snippet
- Clipboard copy action
- Paced live line/function/local tracing

Every menu provides Back and Exit. Language selection comes first, then category, pattern, and learning action.

## Copy a snippet

Inside the menu choose:

```text
Copy snippet to clipboard
```

Direct command:

```bash
python runManually.py --language java --pattern api_gateway --copy-snippet
python runManually.py --language python --pattern circuit_breaker --copy-snippet
```

Windows uses PowerShell `Set-Clipboard`. Linux/macOS use `pbcopy`, `wl-copy`, or `xclip` when available. If no clipboard utility exists, the snippet is saved in the user's cache directory and that path is printed.

## View or save

```bash
python runManually.py --language java --pattern transactional_outbox --show-snippet
python runManually.py --language python --pattern saga_orchestration --show-snippet --save-snippet C:\temp\saga.py
```

## Live execution

```bash
python runManually.py --language python --pattern circuit_breaker --live --live-delay 0.8
python runManually.py --language java --pattern idempotent_consumer --live --live-manual
```

Python uses `sys.settrace`. Java uses `javac`, `javap`, and `jdb`; without `jdb`, the Java snippet still executes normally and the tool limitation is reported.

## Utility

```bash
python runManually.py --list --language java
python runManually.py --list --language python
python runManually.py --doctor
```

No pip/npm packages are required. Java is required only for Java compilation/runtime; the Python side remains usable without a JDK.

## Modular layout

- `runManually.py`: menus, clipboard, and presentation.
- `runManuallyUi.py`: dependency-free local HTTP server and browser interface.
- `runManuallyUi.sh`: executable Unix entry point that invokes Python.
- `catalog.py`: catalog loading and validation.
- `data/patterns.json`: grouped architecture metadata.
- `snippets/java_catalog.py`: 28 Java snippets.
- `snippets/python_catalog.py`: 28 Python snippets.
- `snippets/languages.py`: language routing.
- `live_debugger.py`: Python/JDB live tracing.
- `tests/test_app.py`: complete-program, runtime, CLI, and local HTTP UI tests.

## Tests

```bash
python -m unittest discover -s tests -v
```
