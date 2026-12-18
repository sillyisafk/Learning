# Bedrock Core, the EventBus and your first system design lesson
## Mentor: Chatgpt

**Anshu’s field notes · 03 of 03 · [Issue #26](https://github.com/chandraphp/bedrock-core/issues/26) · [PR #45](https://github.com/chandraphp/bedrock-core/pull/45)**

[Design](#design) · [Runtime](#runtime) · [Read the code](#read-the-code) · [Events](#events) · [Dispatch](#dispatch) · [Examples](#examples) · [Tests](#tests) · [Tradeoffs](#tradeoffs) · [Practice](#practice)

> Start here if “system design” sounds huge. You already made a design decision when you chose three stage subscriptions over a wildcard. You decided where the system should filter messages.

**Scope.** These notes describe the version studied during your first contribution in December 2026. They use the source excerpts, Evidence Log, guide and tests from that session. Links to main can move. For the exact version on your machine, inspect the source at your contribution commit using `git show HEAD:src/bedrock_core/events.py` while that commit is checked out. All Python examples here require the matching local installation. Notebook 01 has dependency-free exercises.

## Design

### One photograph, three observers

Imagine PFC has a photo pipeline. A user uploads a file, the app resizes it, then it saves the image. You need answers to three questions. Did resizing finish? How long did it take? How often does uploading fail?

If every stage directly calls a particular logger, a timer dashboard and a failure counter, adding another observer means editing the producer. An event bus lets the stage announce an event once. Interested observers register separately.

```mermaid
flowchart TD
    P["Image pipeline"] --> R["Resize image"]
    R -->|"Result · resized bytes"| U["Upload image"]
    R -->|"Event · resize completed"| B["EventBus"]
    U -->|"Event · upload failed"| B
    B --> L["Logger · human-readable record"]
    B --> M["Metrics · timing and counts"]
    B --> F["Failure observer · failures only"]
```

**Follow the two kinds of information.** The upload stage needs the resized image to do its job. The logger needs a small description of what happened. You can remove the logger and still resize the photo. If you remove the upload itself, the workflow no longer achieves the same result. This is why a required operation deserves a clear success or failure path.

| Term | Question it answers | Photo example |
|---|---|---|
| Command | What do I want done? | Resize this photo |
| Result | What did that operation return? | Resized bytes or a failure result |
| Event | What happened? | The resize stage completed |
| Event type | Which kind of occurrence? | `STAGE_COMPLETED` |
| Payload | What details travel with it? | Name, source, latency |
| Publisher | Who announces it? | The code running the stage |
| Bus | Who finds interested listeners? | One EventBus instance |
| Subscription | Which callback receives which event? | Register a logger for completed stages |
| Handler | What runs when delivery happens? | Print selected fields |
| Correlation ID | Which events belong to one operation? | `photo-run-17` across several stages |

**System design** includes deciding what each component owns, what crosses its boundary, how components communicate, what happens when one fails and how you diagnose a problem. **Low-level design** zooms in on classes, methods, types, data structures and call order. **High-level design** zooms out to processes, storage, communication, scaling and reliability. A single EventBus connects both perspectives.

The familiar **Observer** pattern has observers register for notifications. In **publish–subscribe**, a publisher sends a message through a channel or intermediary and subscribers express interest. These patterns overlap. Here the bus is the intermediary, enum values are routing keys, and delivery is a direct Python function call in one process.

## Runtime

A Python interpreter runs Python code. This project also calls itself a runtime because it provides application-level machinery for running agent operations, coordinating work and exposing results. GitHub Actions workflows are a separate concept again. They automate repository tasks such as checks on a PR.

| Word in this project | Mental model |
|---|---|
| App | Starting point for configuring and using the library |
| Agent | Developer-facing way to ask for work |
| Runtime | Coordinates execution under the library’s policies |
| Capability | A particular operation the runtime can perform |
| Adapter | Boundary between a capability and a concrete provider |
| ExecutionResult | Outcome and associated operational information |
| Stage | An individual unit of work |
| Workflow | Internal orchestration of stages in the studied version |
| EventBus | A way to observe events published to a particular bus |

```mermaid
flowchart TD
    A["Application"] --> B["App and Agent"]
    B --> C["Runtime"]
    C --> D["Capability"]
    D --> E["Adapter"]
    E --> F["Concrete provider or mock"]
    C --> G["ExecutionResult"]
    G --> A
```

This is a conceptual responsibility map based on the project’s design log. It does not assert the exact call stack or promise that every operation emits every possible event. Your smoke test `App().agent().ask("Hello").output` checks a basic result. Your stage-logging example constructs and publishes synthetic events manually. It needs no provider request.

### Why was EventBus promoted?

The Evidence Log identifies duplicated observation work across tracing, cost accounting and logging. A common subscription mechanism lets separate consumers react to the same facts. Bedrock’s maintainers considered this enough evidence to promote the bus and event types. The same log deferred Workflow and WorkflowResult pending another independent consumer.

**Important distinction.** A project can retain internal workflow code and expose `EventType.WORKFLOW_COMPLETED` publicly. Defining a name for an occurrence makes no promise that the entire workflow engine is a supported public API. A direct import working today is weaker evidence of long-term support than an explicit compatibility policy.

| Project evidence | What to infer |
|---|---|
| `__all__` and API tests | Which names the project deliberately advertises |
| Tests that import internal modules | Maintainers exercise internal behaviour too |
| ADR | Architecture decision record with context and tradeoffs |
| Evidence Log | Why an idea was promoted, rejected or deferred |
| Documentation issue | The scope you were asked to explain |

## Read the code

### The first 20 minutes in a new repository

| Time | Action | Write one sentence |
|---|---|---|
| 0–3 min | Read the issue and acceptance criteria | What would count as finished? |
| 3–6 min | Find the smallest runnable example | What is the visible input and output? |
| 6–10 min | Read one test from its assertions backwards | Which behaviour is guaranteed by this test? |
| 10–15 min | Follow one call into its implementation | What state changes? |
| 15–18 min | Change one input in a scratch experiment | Does the prediction hold? |
| 18–20 min | Summarise the edge case | What could confuse the next reader? |

Your path through this repository was [example](https://github.com/chandraphp/bedrock-core/blob/main/examples/events.py), [tests](https://github.com/chandraphp/bedrock-core/blob/main/tests/test_workflow_and_events.py), [implementation](https://github.com/chandraphp/bedrock-core/blob/main/src/bedrock_core/events.py), [Evidence Log](https://github.com/chandraphp/bedrock-core/blob/main/docs/decisions/evidence-log.md). Follow a single event before reading unrelated providers or retry logic.

```bash
git grep -n 'class EventBus' -- src
git grep -n 'def test_event_bus' -- tests
git grep -n 'EventType.STAGE_FAILED' -- src tests
python examples/events.py
python -m pytest -v tests/test_workflow_and_events.py -k event_bus
```

In VS Code, Ctrl+P finds a file, Ctrl+Shift+F searches the workspace and F12 jumps to a definition when language support is configured. Put a breakpoint inside `publish`. Watch `event.event_type`, the wildcard group, the type-specific group and history length. Step into the handler, then step out. Avoid printing raw sensitive payloads while debugging.

## Events

### The thirteen enum members you documented

| Group | Member | Wire-friendly string | Meaning |
|---|---|---|---|
| Workflow | `WORKFLOW_STARTED` | `workflow.started` | Workflow begins |
| Workflow | `WORKFLOW_COMPLETED` | `workflow.completed` | Workflow succeeds |
| Workflow | `WORKFLOW_FAILED` | `workflow.failed` | Workflow fails |
| Stage | `STAGE_STARTED` | `stage.started` | Stage begins |
| Stage | `STAGE_COMPLETED` | `stage.completed` | Stage succeeds |
| Stage | `STAGE_FAILED` | `stage.failed` | Stage fails |
| Prompt | `PROMPT_STARTED` | `prompt.started` | Prompt processing begins |
| Prompt | `PROMPT_COMPLETED` | `prompt.completed` | Prompt processing completes |
| Retrieval | `RETRIEVAL_STARTED` | `retrieval.started` | Lookup begins |
| Retrieval | `RETRIEVAL_COMPLETED` | `retrieval.completed` | Lookup completes |
| Tool | `TOOL_STARTED` | `tool.started` | Tool execution begins |
| Tool | `TOOL_COMPLETED` | `tool.completed` | Tool execution succeeds |
| Tool | `TOOL_FAILED` | `tool.failed` | Tool execution fails |

This is a vocabulary. To prove when an event is emitted, find the publisher and a matching test. Do not invent `PROMPT_FAILED` or `RETRIEVAL_FAILED` by analogy. A defined enum member alone does not establish lifecycle ordering, retry counts or automatic emission.

### Three things that look similar

1. `EventType.STAGE_COMPLETED` is the routing label.
2. `StageEvent` is a Python class with stage-specific fields.
3. `StageEvent(event_type=..., source=...)` constructs one event object. Construction alone sends nothing.

```mermaid
classDiagram
    class RuntimeEvent {
        event_type
        source
        timestamp
        correlation_id
        metadata
        to_dict()
    }
    class StageEvent {
        stage_name
        latency_ms
        tokens_in
        tokens_out
        error
    }
    class PromptEvent {
        model
        tokens_in
        tokens_out
        latency_ms
        cost_usd
    }
    class RetrievalEvent {
        query
        hits
        latency_ms
        top_score
    }
    RuntimeEvent <|-- StageEvent
    RuntimeEvent <|-- PromptEvent
    RuntimeEvent <|-- RetrievalEvent
```

| Base field | Default or requirement | Common trap |
|---|---|---|
| `event_type` | Required | Supply the enum member so `.value` works |
| `source` | Required | Component name, which may differ from `stage_name` |
| `timestamp` | `time.time` factory | Creation time, not necessarily publish time |
| `correlation_id` | None | Set one explicitly to link manually generated events |
| `metadata` | New dictionary when omitted | Can contain sensitive or non-serialisable objects |

`latency_ms` is elapsed time in milliseconds. Its default 0.0 in a synthetic start event is not a measured duration. Token counts refer to the model's units of input and output. Cost is a separate field. `to_dict()` prepares a Python dictionary, not guaranteed valid JSON for arbitrary metadata. It does not guarantee redaction.

## Dispatch

### The constructor, in plain English

| Internal state | Initial value | Responsibility |
|---|---|---|
| `_subscribers` | `{}` | Map an event type or None to a list of handlers |
| `_history` | `[]` | Retain published event references |
| `_record_history` | True | Enable recording by default |

These internal attributes explain the design. Application code should use the public API. Each new `EventBus()` has its own state. The module also defines `get_event_bus()` and `set_event_bus(bus)` for its default bus. Replacing a default does not rewrite references already held elsewhere. For a small test, explicitly pass or reuse the same instance.

### Public API at a glance

| Call | Effect | Return |
|---|---|---|
| `bus.subscribe(fn)` | Add a wildcard listener | Same bus |
| `bus.subscribe(fn, kind)` | Append to one type’s list | Same bus |
| `bus.publish(event)` | Record by default, then call matching handlers | None |
| `bus.unsubscribe(fn)` | Remove that exact listener from wildcard registrations | None |
| `bus.unsubscribe(fn, kind)` | Remove that exact listener from one group | None |
| `bus.history` | Copy the outer list | `list[RuntimeEvent]` |
| `bus.events_of_type(kind)` | Collect matching recorded event objects | `list[RuntimeEvent]` |
| `bus.clear_history()` | Empty stored history and preserve subscriptions | None |

**Registration.** `setdefault(event_type, []).append(handler)` retrieves the existing list or inserts one, then appends. Two registrations under one key give two list entries. Returning `self` enables chaining.

**Publishing.** For a normal event, the reviewed implementation follows this path.

```mermaid
flowchart TD
    A["publish receives the event"] --> B{"Recording enabled?"}
    B -->|"Yes"| C["Append event to history"]
    B -->|"No"| D["Choose wildcard group first"]
    C --> D
    D --> E{"Next handler in group?"}
    E -->|"Yes"| F["Call handler with the event"]
    F -->|"Returns"| E
    F -->|"Raises Exception"| G["Ignore this exception"]
    G --> E
    E -->|"No"| H{"Wildcard group finished?"}
    H -->|"Yes, first pass"| I["Select matching type group"]
    I --> E
    H -->|"Second group finished"| J["Return None"]
```

Lookup uses `get(key, [])`. Missing keys yield empty loops. Wildcard handlers receive the actual event object. None is only the routing key. Handlers run in registration order within each group. A wildcard registered later can run before a specific handler registered earlier. A callback registered twice can be called twice. The bus ignores ordinary `Exception` subclasses around each callback. Never infer a handler succeeded just because publication returned.

### Replay the puzzle you solved

| Dictionary key | Registered callbacks |
|---|---|
| None | email |
| STAGE_STARTED | instagram, whatsapp |
| STAGE_FAILED | email |

| Publication | Wildcard pass | Specific pass | Total callback calls | History length after |
|---|---|---|---:|---:|
| STAGE_STARTED | email | instagram, whatsapp | 3 | 1 |
| STAGE_FAILED | email | email | 2 | 2 |
| WORKFLOW_COMPLETED | email | empty | 1 | 3 |

**Count the right thing.** Three keys, four registrations, three publications and six callback calls. A list may even be empty after unsubscribe while its key remains. Counting dictionary keys tells you very little about the number of active registrations.

### Your history exercise, with both kinds of state visible

| Action on a fresh bus | Active registrations | History length |
|---|---:|---:|
| Register one logger for each stage type | 3 | 0 |
| Publish start, completion, failure, workflow completion | 3 | 4 |
| Unsubscribe from stage start | 2 | 4 |
| Publish the same stage start again | 2 | 5 |
| Clear the list returned by `bus.history` | 2 | 5 |
| Call `bus.clear_history()` | 2 | 0 |
| Publish stage completion | 2 | 1 |

Repeated publication of the same instance creates another history entry. History contains references. Later mutation may affect more than one entry. Registering a new handler does not replay old events.

## Examples

Use the WSL environment from notebook 02. Each block runs independently in the studied checkout. The examples use synthetic data and do not call an AI provider. The assertions give you stronger checks than “it exited successfully.” These learning variants are separate from the four examples you manually tested for the PR.

### 1 · Wildcard and specific listeners

```python
from bedrock_core.events import EventBus, EventType, RuntimeEvent

bus = EventBus()
calls = []


def on_stage(event: RuntimeEvent) -> None:
    calls.append(("stage", event.source))


def on_any(event: RuntimeEvent) -> None:
    calls.append(("all", event.source))


bus.subscribe(on_stage, EventType.STAGE_COMPLETED)
bus.subscribe(on_any)
bus.publish(RuntimeEvent(EventType.WORKFLOW_STARTED, "pipeline"))
bus.publish(RuntimeEvent(EventType.STAGE_COMPLETED, "resize"))
assert calls == [("all", "pipeline"), ("all", "resize"), ("stage", "resize")]
assert len(bus.history) == 2
print(calls)
```

Notice that the specific callback was registered first and ran after the wildcard. This test also demonstrates that a plain RuntimeEvent can carry a stage label.

### 2 · Log every stage type, even when only base fields exist

```python
from bedrock_core.events import EventBus, EventType, RuntimeEvent, StageEvent

bus = EventBus()
lines = []


def log_stage(event: RuntimeEvent) -> None:
    line = f"{event.event_type.value} | {event.source}"
    if isinstance(event, StageEvent):
        line += f" | {event.stage_name} | {event.latency_ms:.1f} ms"
    if event.event_type == EventType.STAGE_FAILED:
        line += " | stage failed"
    lines.append(line)
    print(line)


for kind in (EventType.STAGE_STARTED, EventType.STAGE_COMPLETED, EventType.STAGE_FAILED):
    bus.subscribe(log_stage, kind)

common = dict(source="image_pipeline", correlation_id="photo-run-17")
bus.publish(StageEvent(EventType.STAGE_STARTED, stage_name="resize", **common))
bus.publish(StageEvent(EventType.STAGE_COMPLETED, stage_name="resize",
                       latency_ms=235.5, **common))
bus.publish(StageEvent(EventType.STAGE_FAILED, stage_name="upload",
                       latency_ms=120.0, error="private detail", **common))
bus.publish(RuntimeEvent(EventType.WORKFLOW_FAILED, **common))
assert len(lines) == 3
assert len(bus.history) == 4
assert "private detail" not in "".join(lines)
assert lines[-1].endswith("stage failed")
```

Expected output

```text
stage.started | image_pipeline | resize | 0.0 ms
stage.completed | image_pipeline | resize | 235.5 ms
stage.failed | image_pipeline | upload | 120.0 ms | stage failed
```

`**common` expands the dictionary into named arguments. All four synthetic events share the same correlation ID. This example chooses a failed workflow for a failed upload. Your PR used workflow completion as a filter check. Either workflow label is outside these three subscriptions. Neither example automatically executes a real workflow.

### 3 · Remove the correct subscription

```python
from bedrock_core.events import EventBus, EventType, RuntimeEvent

bus = EventBus()
seen = []
handler = seen.append
kind = EventType.STAGE_STARTED
event = RuntimeEvent(kind, "camera")
bus.subscribe(handler).subscribe(handler, kind)
bus.publish(event)
assert len(seen) == 2
bus.unsubscribe(handler)
bus.publish(event)
assert len(seen) == 3
bus.unsubscribe(handler, kind)
bus.publish(event)
assert len(seen) == 3
assert len(bus.events_of_type(kind)) == 3
copy = bus.history
copy.clear()
assert len(bus.history) == 3
bus.clear_history()
assert bus.history == []
print("Three publications, three callback calls, history cleared")
```

The three publication counts are 2, 1 and 0. The same total as the number of publications is a coincidence. Keep the original callable. The implementation uses identity filtering and removes every matching registration in the selected group.

### 4 · Prove a broken handler does not stop the next one

```python
from bedrock_core.events import EventBus, EventType, RuntimeEvent

bus = EventBus()
trace = []


def broken(event: RuntimeEvent) -> None:
    trace.append("entered")
    raise ValueError("deliberate practice failure")


def working(event: RuntimeEvent) -> None:
    trace.append("continued")


bus.subscribe(broken).subscribe(working)
bus.publish(RuntimeEvent(EventType.WORKFLOW_STARTED, "demo"))
assert trace == ["entered", "continued"]
assert len(bus.history) == 1
print(trace)
```

Why assert after publishing? An `AssertionError` raised inside a subscriber is an `Exception` too. This bus may swallow it. Record evidence in the callback and assert outside. For a mysterious silent logger, call it directly with a sample event first so you can see the traceback.

## Tests

### Read assertions as evidence

| Test from your uploaded file | Evidence | Limit of the claim |
|---|---|---|
| `test_event_bus_subscribe_and_publish` | A wildcard receives one workflow-started event | Does not test duplicates |
| `test_event_bus_type_filter` | Two total events, one matching a particular stage type | The “stage” listener receives one selected type |
| `test_event_bus_bad_handler_does_not_crash_runtime` | Division by zero in a subscriber does not escape publication | Test alone does not show another handler ran |
| `test_event_bus_history_and_filter` | Two events recorded without subscribers, one filtered match | Does not prove persistence |
| `test_export_event_does_not_emit_arbitrary_metadata` | Export path restricts metadata | A custom print callback has no equivalent guarantee |
| `test_workflow_failure_events_do_not_emit_exception_message` | Failure detail can remain in a result while staying out of workflow event history | Manually created events may still carry raw errors |
| `test_workflow_correlation_id_consistent` | Nonempty IDs in the tested run form one set member | Does not prove every event has an ID |
| `test_workflow_not_in_public_api` | Workflow and WorkflowResult excluded from the tested public export list | Internal code can still import them |

The tests also demonstrate `5 → double → 10 → add ten → 20`. A retryable stage can succeed on its second attempt. A non-retryable failure stops after one in that test. The orchestration layer owns retry policy. Publishing a failed-stage event does not retry the stage or replay a failed subscriber.

### A quick debugging checklist

1. Did both sides use the same bus instance? A new `EventBus()` has no knowledge of your previous registrations.
2. Did you register before publishing? History does not replay automatically.
3. Is the routing label correct? Compare the Enum member and `.value`.
4. Does the handler accept one event? A missing parameter or bad f-string can fail silently.
5. Is the class guard too strict? Log common fields before narrowing.
6. Too many outputs? Look for duplicate registration, a wildcard plus a matching type, or repeated publications.
7. Unsubscribe ineffective? Check both the group and exact callable identity.
8. Do counts look wrong? Count publications, deliveries and history entries separately.

## Tradeoffs

### What does the bus actually guarantee here?

| Concern | Design in the reviewed implementation | Practical consequence |
|---|---|---|
| Coupling | Producers know event data, listeners register separately | Easy to add an observer, event shape still matters |
| Time | Direct synchronous callbacks | A slow callback can delay the publisher |
| Space | Lists retain registrations and event references | Long-running processes need an intentional retention plan |
| Failure | Ordinary subscriber exceptions are ignored | Other observers can continue, silent loss is possible |
| Ordering | Wildcards first, then matching callbacks, ordered within groups | Avoid relying on registration order for business rules |
| Delivery | Matching registrations are invoked per publication | Duplicate registration can duplicate side effects |
| Lifetime | In-memory, per bus instance | No built-in durable log, cross-process delivery or replay |
| Concurrency | No explicit coordination is visible in the reviewed loop | Avoid promising thread safety or mutating subscriptions during dispatch |

A callback that publishes again enters another publish call before the outer loop finishes. Publishing the same type unconditionally from its own handler can create a recursive loop. An `async def` callback returns a coroutine when called. This synchronous bus does not await it. Use regular handlers unless there is an explicit async integration.

### How expensive is it?

Let W be wildcard registrations, T matching type registrations, H recorded events and G entries in the selected group. Ignoring user code, assume ordinary average dictionary lookup and amortised list append.

| Operation | Typical work | Explanation |
|---|---|---|
| Subscribe | O(1) amortised | Lookup plus one append |
| Publish | O(1 + W + T) plus handler work | Two lookups, optional append, visit matching entries |
| Unsubscribe | O(G) | Build a filtered list |
| Read history | O(H) time and extra references | Shallow copy |
| Filter history | O(H) time | Scan all events, allocate matching results |
| Clear history | O(H) to release references | Objects still referenced elsewhere survive |

If handlers take 2, 3 and 1 seconds, the publisher spends roughly 6 seconds waiting, plus dispatch overhead. Processing an event per second would be unsustainable in a single serial path taking six seconds per event. Adding a queue can absorb bursts. A queue alone cannot fix a permanent gap between arrival rate and service rate.

### When would you change the design?

```mermaid
flowchart TD
    A{"Must the caller know the outcome now?"} -->|"Yes"| B["Direct call with explicit result"]
    A -->|"No"| C{"Small local observers?"}
    C -->|"Yes"| D["In-process event bus"]
    C -->|"No"| E{"One worker should handle each job?"}
    E -->|"Yes"| F["Work queue with acknowledgement"]
    E -->|"No"| G["Broker topics for independent consumers"]
```

These are starting points. A broker may provide several patterns. Whether messages survive restarts or can be replayed depends on the product and configuration.

| Design | Photo use case | Question to ask |
|---|---|---|
| Direct call | Validate the file before saving | How do I propagate a failure? |
| In-process bus | Update a local progress display | Is it OK if this observer misses an event? |
| Work queue | Let one available worker generate a thumbnail | If a job runs twice, can it safely overwrite its own output? |
| Broker-backed pub/sub | Deliver upload events to indexing and analytics independently | Can a slow consumer catch up? |
| Retained event log | Rebuild a derived view by replaying past events | How long must events remain readable? |

**Useful system-design vocabulary**

- **Fan-out** means one publication reaches several interested listeners. **Competing consumers** share one stream of jobs so each job normally goes to one worker in that group.
- **Latency** is time per operation. **Throughput** counts operations completed per unit time. **Backpressure** slows or limits incoming work when consumers lag.
- **Acknowledgement** records that a consumer handled a delivery. A crash before acknowledgement can lead to redelivery. **Idempotency** means repeating an operation has the same intended effect as doing it once.
- **Durability** describes what survives failure. **Replay** means processing retained events again. A Python list in a running process is insufficient for either across a restart.
- **Correlation ID** groups related steps. A separate unique event or operation ID may be needed for deduplication. Dropping all messages sharing a correlation ID would discard legitimate later stages.
- **Observability** uses outputs to understand behaviour. A log describes one occurrence, a metric aggregates measurements and a trace connects related work. Prefer selected fields. Raw prompts, queries, metadata and exception strings may expose private details.

### Design exercise from your own project

In CrisisFlow, imagine that a report was saved, a progress display needs updating and a response team must acknowledge dispatch. Which operations belong on a best-effort local bus?

**Reasoned answer.** A local progress display may tolerate missing an update if it can reload current state. Saving a report needs an explicit outcome. Dispatch needs durable tracking, acknowledgement and a plan for retry, duplicate handling and human escalation. A swallowed callback error cannot establish that a required action succeeded. This is a conceptual design exercise, not an operational emergency system.

## Practice

1. A wildcard and specific handler both point to the same function. Publish a matching event, remove the wildcard, publish again. How many calls?
2. You subscribe after five events. How many old events arrive automatically?
3. Can one plain RuntimeEvent match a stage subscription?
4. What if you clear a copy of history and then clear the actual history?
5. Your callback raises after appending to a list. What remains?
6. Would an external broker automatically make a handler run exactly once?

**Answer key.** (1) Three, two then one. (2) Zero. (3) Yes, routing uses the event type. (4) Only clearing the internal history removes its entries. Subscriptions survive both. (5) The append remains and subsequent callbacks can run. (6) No. Delivery, retries and downstream effects must be reasoned about together.

**Explain it in an interview.** “I documented a synchronous Python event bus. I traced how it routes events to wildcard and type-specific callbacks, tested the examples and checked how history behaves without listeners. One subtlety was that a base event can carry a stage label, so I logged common fields first and checked the class before reading stage fields.”

That account describes your documentation contribution accurately. You can explain the engine without claiming you implemented it.
