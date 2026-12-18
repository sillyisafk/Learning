# Python through your first open-source contribution
## Mentor: Chatgpt

**Anshu’s field notes · 01 of 03 · bedrock-core · issue #26 → PR #45**

> The whole EventBus becomes easier to read once you can answer two questions. What object does this name refer to? Who calls it, and when?

[Callbacks](#callbacks) · [Identity](#identity) · [Dictionaries](#dictionaries) · [Types](#types) · [Enums](#enums) · [Dataclasses](#dataclasses) · [Inheritance](#inheritance) · [Errors](#errors) · [Lab](#lab)

**How to use these notes.** Each Python block stands alone and uses only the standard library. Use Python 3.10+ for the type syntax. Predict, run, change one line, explain the difference. The classes here are teaching examples. Notebook 03 uses the repository itself. Diagrams use Mermaid. In a viewer without Mermaid support, read the explanation beside each diagram.

## Callbacks

### Start with the puzzle that tripped you up

```python
def greet():
    print("Hello Anshu")


x = greet
y = greet()
print(x is greet)
print(y)
x()
```

| Line | What happens right now | Visible output |
|---|---|---|
| `def greet(): …` | Make a function and bind the name | Nothing |
| `x = greet` | Give that function another name | Nothing |
| `y = greet()` | Run the body, bind its return value to `y` | Hello Anshu |
| `print(x is greet)` | Both names identify the same object | True |
| `print(y)` | Falling off the end returned `None` | None |
| `x()` | Call the original function again | Hello Anshu |

Printing `x` itself usually gives a representation such as `<function greet at ...>`. Its address can change. A function can print ten lines and still return `None`. A function can return 42 without printing anything. The interactive interpreter echoes many expression results automatically, which can hide this distinction.

**A callback is a role.** You give another piece of code something callable. It decides when to invoke it and which arguments to supply. This can happen immediately, later in the same call, or after a later event. The word “callback” makes no timing guarantee.

```python
def double(n):
    return n * 2


def square(n):
    return n ** 2


def process(value, callback):
    return callback(value)


for operation in [double, square]:
    print(process(5, operation))  # 10, then 25
```

Replacing the list with `[double(5), square(5)]` builds `[10, 25]` before the loop. Python then attempts to call an integer. Similarly, `bus.subscribe(log_event())` runs `log_event` while Python is evaluating the arguments. A missing event argument raises immediately. Even if you supplied one, a print-only callback would return `None`.

### Why the tests can pass a list method

```python
received = []
handler = received.append
print(callable(handler))          # True
result = handler("stage.started")
print(received)                   # ['stage.started']
print(result)                     # None
```

`received.append` is a **bound method**. It remembers which list to change. The bus only needs to provide the event. For an identity-based unsubscribe, keep `handler` and pass that same object twice. Reading `received.append` again can produce a different method object. The same warning applies to two separately written lambdas.

```mermaid
sequenceDiagram
    participant A as Application
    participant B as Bus
    participant L as List
    A->>B: Register saved append method
    A->>B: Publish event
    B->>L: Call saved method with event
    L-->>B: Return None
    B-->>A: Return after callbacks
```

## Identity

```python
a = [10, 20]
b = a
c = a.copy()
b.append(30)
print(a, b, c)
print(a is b, a == b, a is c, a == c)
b = [99]
print(a, b)
```

Expected results are `[10, 20, 30] [10, 20, 30] [10, 20]`, then `True True False False`, then `[10, 20, 30] [99]`.

```mermaid
flowchart TD
    A["a"] --> X["Original list after append · 10, 20, 30"]
    B["b before reassignment"] --> X
    C["c"] --> Y["Shallow copy · 10, 20"]
    D["b after reassignment"] --> Z["New list · 99"]
```

- **Mutation** changes the object. All aliases can see the change.
- **Reassignment** redirects a name. It leaves the previously referenced object alone.
- **Identity** (`is`) asks whether two references point to one object. Use `is None` for the singleton.
- **Equality** (`==`) uses the type’s comparison rules. Lists compare elements. A plain class with no custom equality normally uses identity. A default dataclass compares participating fields of the same concrete class. Avoid `is` for strings and numbers even when a small example happens to work.

### The shallow-copy trap in event history

```python
history = [{"stage": "resize", "tags": []}]
copy = list(history)
copy[0]["tags"].append("slow")
copy.clear()
print(history)  # [{'stage': 'resize', 'tags': ['slow']}]
```

The outer lists differ. Both originally held a reference to the same dictionary. When `bus.history` returns a shallow copy, clearing that copy leaves history intact. Mutating a recorded event through the copy can change what another reader sees. Treat received events as read-only unless mutation is intentional.

## Dictionaries

**One key maps to one value. That value can hold many handlers.** In the club example there are three keys and five registrations.

```python
clubs = {}
for key, person in [("PFC", "Anshu"), ("PFC", "Lily"), ("Vyom", "Anshu"),
                    ("PFC", "Nono"), (None, "Lily")]:
    clubs.setdefault(key, []).append(person)

print(clubs["PFC"])                 # ['Anshu', 'Lily', 'Nono']
print(len(clubs), sum(map(len, clubs.values())))  # 3 5
print(clubs.get("GDSC", []))        # []
print("GDSC" in clubs)              # False
```

| Operation | Key exists | Key missing | When to use |
|---|---|---|---|
| `d[k]` | Existing value | `KeyError` | Missing data means a bug |
| `d.get(k, [])` | Existing value | Temporary empty list | Publishing to zero listeners is OK |
| `d.setdefault(k, [])` | Existing value | Insert and return empty list | Registering a handler |
| `d[k] = [h]` | Replace entire list | Create list | Intentional replacement |
| `k in d` | True | False | Check keys, not values |

Read `d.setdefault(k, []).append(h)` as two operations. First get or create the actual stored list. Then append to that list. The whole expression returns `None` because `append` does. A common bug is `d.get(k, []).append(h)`. When the key is absent the temporary list disappears. Another bug is `d[k] = d[k].append(h)`, which replaces the list with `None`.

### Comprehensions and identity

```python
def notify(event):
    print(event)


def log(event):
    print(event)


handlers = [notify, log, notify]
remaining = [h for h in handlers if h is not notify]
print(remaining == [log])  # True
```

Read the middle first, then the condition, then the expression on the left. For each `h` in the list, keep it if it is a different object from `notify`. This removes **all** identical occurrences in that list. It leaves other lists alone.

## Types

| Syntax | Say it out loud |
|---|---|
| `name: str` | This name is intended to hold text |
| `value: str \| None = None` | Text or None is allowed, with None as the default |
| `dict[str, list[int]]` | String keys map to lists of integers |
| `def f(x: int) -> None` | Accept an integer, return no meaningful value |
| `Callable[[str, int], bool]` | Accept text and an integer, return a Boolean |
| `Callable[[], None]` | Accept no arguments and return None |
| `Callable[[int], tuple[int, int]]` | Accept an integer and return one pair |
| `dict[str, Any]` | String keys, values whose types are unchecked here |

The inner brackets in `Callable[[int], int]` describe the parameter list. The return slot holds one type. `[int]` is a list expression, so `Callable[[int], [int]]` is a mistake. For a function returning a list use `Callable[[int], list[int]]`.

```python
from collections.abc import Callable

Operation = Callable[[int], int]  # type alias


def square(n: int) -> int:
    return n * n


operation: Operation = square    # a variable holding a function
print(operation(6))             # 36
```

A type alias describes a shape. Creating the alias does not register or execute a callback. The repository’s `Handler = Callable[["RuntimeEvent"], None]` uses a quoted forward reference because the class is defined later. `TypeVar`, when you see it, names a type that can be shared across annotations. A bound limits which types are allowed. A declaration alone never dispatches an event.

**Optional value vs optional argument.** `def f(x: str | None)` still requires an argument. `f(None)` is allowed. Adding `= None` permits `f()`. Similarly, a missing dictionary key and a stored value of None are different. Use `key in d` when you need to distinguish them.

Python usually leaves annotations unenforced at runtime. Mypy can flag an unsafe call before execution. `isinstance` performs an actual runtime check. A callback promising to handle any RuntimeEvent must handle the possibility that no stage-specific fields exist. Filtering by an enum does not change the object's class.

## Enums

```python
from enum import Enum


class CameraMode(str, Enum):
    PORTRAIT = "portrait"
    NIGHT = "night"


a = CameraMode.PORTRAIT
b = CameraMode("portrait")       # look up by value
c = CameraMode["PORTRAIT"]       # look up by name
print(a is b is c)               # True
print(a.name, a.value)           # PORTRAIT portrait
print(a == "portrait")           # True for this string mixin
print([item.value for item in CameraMode])
```

Members already exist when Python finishes creating the enum class. `CameraMode()` lacks a value. `CameraMode("video")` raises `ValueError`, `CameraMode["VIDEO"]` raises `KeyError` and `CameraMode.VIDEO` raises `AttributeError`. A plain `Enum` does not automatically compare equal to its raw string. Use `.value` when printing the underlying text.

For your PR, `EventType.STAGE_COMPLETED` is the member, `"stage.completed"` is its value and `"EventType.STAGE_COMPLETED"` is just a different string. The event object carries this member alongside the source, timestamp and other data.

## Dataclasses

A class describes a kind of object. Calling a normal class usually constructs a new instance. Inside an instance method, `self` refers to that instance. `event.label()` passes the instance implicitly. A decorator such as `@dataclass` processes the class when it is defined.

```python
from dataclasses import dataclass, field
import time


@dataclass
class Photo:
    filename: str
    tags: list[str] = field(default_factory=list)
    created: float = field(default_factory=time.time)


one = Photo("sunset.jpg")
two = Photo("lily.jpg")
one.tags.append("golden hour")
print(one.tags, two.tags)           # ['golden hour'] []
print(one.tags is two.tags)          # False
print(one.tags is one.tags)          # True
```

| Expression | When evaluated | Meaning |
|---|---|---|
| `price: int = 0` | Class definition | Reusable immutable default |
| `created: float = time.time()` | Class definition | Future instances reuse this timestamp if omitted |
| `field(default_factory=time.time)` | Factory called for each omitted argument | Compute the time at creation |
| `field(default_factory=dict)` | Factory called for each omitted argument | Fresh dictionary |
| `field(default_factory=list())` | Creates a list immediately | The instance initializer cannot call a list |

A fresh default appears once per instance when omitted. Repeated attribute access retrieves the existing value. Two timestamps can be equal even when obtained by separate calls. Explicitly passing one dictionary to two instances can still share it. A normal function default like `def save(tags=[]):` also persists across calls. Use `None` and initialise inside when you want a fresh list. Dataclasses reject a direct mutable list or dictionary default.

By default a dataclass generates `__init__`, `__repr__` and field-based `__eq__`. Equality may include time and metadata, so compare relevant fields in tests. A class containing annotations alone does not gain the same generated constructor.

## Inheritance

```python
from dataclasses import dataclass


@dataclass
class Event:
    source: str

    def to_dict(self):
        return {"source": self.source}


@dataclass
class Stage(Event):
    name: str = ""

    def to_dict(self):
        data = super().to_dict()
        data.update({"name": self.name})
        return data


event = Stage("image_pipeline", "resize")
print(isinstance(event, Event), type(event) is Event)  # True False
print(event.to_dict())  # {'source': 'image_pipeline', 'name': 'resize'}
```

The child dataclass constructor includes inherited dataclass fields. `super()` looks up the next implementation in Python’s method resolution order on this same object. Here it finds `Event.to_dict`. Starting with `{}` would drop the source from the exported dictionary while the object still has a source. `update` mutates the dictionary and returns None. Avoid `return data.update(...)`.

A single leading underscore signals internal use. A property such as `bus.history` runs getter code on attribute access. Adding parentheses would try to call the returned list. An early `return` in a callback exits that callback only. In the final logger, common fields print first, then `isinstance` guards the extra fields so a base event is still visible.

## Errors

### Your f-string bug, explained

```python
latency_ms: float = 235.56
print(f"Latency: {latency_ms:.1f} ms")  # Latency: 235.6 ms
print(f"{0.856:.1%}")                   # 85.6%
print(f"{7:03d}")                       # 007
```

In a declaration the colon introduces a type. Inside an f-string placeholder the colon introduces formatting. `{name: str}` tries to format text using an invalid specifier. Plain `{name}` is enough. `if event.error` skips both None and the empty string. `if event.error is not None` treats an empty string as present.

| Symptom | First question | Smallest check |
|---|---|---|
| `SyntaxError` at import | Did I write import twice? | `from module import name` |
| Missing positional argument | Did I call the handler at registration? | Pass `logger` |
| Object is not callable | Did I save a return value? | `print(type(x), callable(x))` |
| `AttributeError` on stage name | Is the event a base object? | `print(type(event))` |
| `KeyError` on an unused type | Should zero handlers be valid? | Use `get(key, [])` |
| Expected text never appears | Could the bus have caught an exception? | Call the function directly |
| Output appears twice | Did two registrations match? | Trace wildcard and specific lists |
| Name works in the REPL only | Is a previous definition hiding an import? | Run a new process |

When a handler raises, Python looks up the call stack for a matching `except`. The reviewed bus catches `Exception` around each invocation. An invalid format string can disappear silently. Put test assertions **after** publishing, outside that catch. A passing process exit code alone can miss missing output.

## Lab

Build the core mechanism from memory. This miniature deliberately omits history, exception handling and unsubscription. It is a learning model.

```python
class MiniBus:
    def __init__(self):
        self.groups = {}

    def subscribe(self, fn, kind=None):
        self.groups.setdefault(kind, []).append(fn)
        return self

    def publish(self, kind):
        for key in (None, kind):
            for fn in self.groups.get(key, []):
                fn(kind)


seen = []
save = seen.append
bus = MiniBus()
bus.subscribe(save, "failed").subscribe(save)
bus.publish("started")
bus.publish("failed")
assert seen == ["started", "failed", "failed"]
assert len(bus.groups) == 2
print(seen)
```

**Predict before changing it**

1. What if `subscribe` omits `return self`?
2. What if you replace `setdefault` with `get` on a new bus?
3. Why do two callback calls for one failed event make sense?
4. If a callback prints and then raises, is the printed line reversed?

**Answer key**

1. The first call registers its handler but returns None. The second chained method lookup fails.
2. Each append changes a temporary list. The dictionary stays empty.
3. The same callable is registered in two groups. Both groups match.
4. No. Exceptions do not undo side effects already performed.

**Reading habit for your next repo.** Find one passing test. Circle the inputs and assertions. Follow the first call into its definition. Give each object a concrete sample value and walk one branch. Then change one input and predict the next assertion. This is the same technique you used on your first unfamiliar Python codebase.

The original study material is [PR #45](https://github.com/chandraphp/bedrock-core/pull/45).
