# CLAUDE.md

Guidance for working in this repository.

## Project

MCP server exposing a Centreon instance's monitoring and configuration APIs as MCP tools.
Python 3.14 (`>=3.13` supported), [FastMCP](https://gofastmcp.com), `httpx`, Pydantic. Managed with `uv`.

Runs as an HTTP MCP server (`transport="http"`), not stdio.

Tracked in the `MON` Jira project — reference tickets as `MON-<id>` in branches, commits and PRs.
The work is attached to epic `MON-197998` — *MCP Server for basic configuration*.

## Commands

```shell
uv sync --dev                                              # install deps
uv run centreon-mcp-server                                 # start the server
uv run ruff check .                                        # lint (CI gate)
uv run ruff format .                                       # format (line-length 100, not CI-gated)
uv run mypy centreon_mcp                                   # type check (clean; keep it that way)
uv run pytest tests -q                                     # tests
uv run coverage run --source centreon_mcp -m pytest tests && uv run coverage report
```

Configuration comes from the environment (or `.env`, loaded via `python-dotenv`); see the README
table for the full set. `CENTREON_AUTH_PLUGIN` selects the authentication plugin (default `none`),
and the Centreon connection settings belong to that plugin: the `none` plugin requires
`CENTREON_BASE_URL` and refuses to start without it. `CENTREON_API_VERSION` (`settings.api_version`,
`25.10` or `26.10`, default `25.10`) selects the one Centreon Web API version the server targets.
The `FastMCP` app is built at import time as the module-level `mcp` in `centreon_mcp/__main__.py`
(it must exist for `@mcp.custom_route`, which registers the unauthenticated `GET /health` liveness
probe; it never contacts Centreon). `main()`
then loads the plugin, attaches its provider with `mcp.auth = auth.plugin.provider()` — FastMCP only
reads it when `run()` builds the HTTP app — mounts the built-in components plus
`auth.plugin.components()`, hides the components tagged only with other API versions (the
`Settings.api_version` literal values: `mcp.disable` them, then `mcp.enable` the configured one),
and runs. `lifespan` calls
`platform/versions` on every tenant returned by `plugin.tenants()` to prove connectivity, and
logs one warning naming each tenant that runs another `major.minor` than `CENTREON_API_VERSION`,
without refusing to start. Tenants resolved per request, outside `tenants()`, are not checked.

## Architecture

Three layers, and almost every change touches them in this order:

1. **`centreon_mcp/types/`** — one module per Centreon entity. Each declares the entity as two
   classes: a client named after the entity (`Host`), which is not a `BaseModel` and composes the
   CRUD mixins it supports, and a `<Entity>View` data model (`HostView`, subclass of `BaseView` in
   `utils/base.py`), which is both the parsed Centreon response and the MCP output contract. The
   module also declares the `*Filter`, `*Order` and `*Params` companions. This is where all
   Centreon API knowledge lives (endpoint paths, field names, quirks). Reshaping a response that
   diverges from what we expose (`AliasPath`, `field_validator(mode="before")`, as in
   `host_group.py` and `time_period.py`) stays on the view.
2. **`centreon_mcp/utils/mixins/`** — generic, reusable HTTP behaviour: `CreateMixin`, `ReadMixin`,
   `ListMixin`, update (via `PutMixin`/`PatchMixin`), `DeleteMixin`, `SetMixin`, `CountMixin`.
   `base.py` declares them, abstract and prefixed with `Base` (`BaseCreateMixin`,
   `BaseListMixin`, `BaseUpdateMixin`, …: class vars and abstract methods), next to `BaseMixin`
   and `dispatch`. Its only implementation is `BasePatchMixin`: `update` calls `patch`, which
   sends the body as the `patch_content_type` class var each version module sets. The other
   implementations live in the version modules: `v25_10.py` implements every mixin on the legacy
   API (`search` filters, `application/json` PATCH); `v26_10.py` implements `ListMixin` (one
   filter as query parameters, JSON-LD for the total, no OR, no sorting) and sets the
   `PatchMixin` content type to `application/merge-patch+json` for API Platform, and re-exports
   the others from `v25_10.py`. A client imports its mixins from its
   version module; the registries' `dispatch` calls key on the `Base*` classes, so that clients of
   both versions are filed alike.
   A client gets an operation by inheriting the mixin, parameterised with its own types; the mixins
   returning data (`ReadMixin[V]`, `ListMixin[F, O, V]`, `CountMixin[F, V]`, `PutMixin[P, F, V]`) are
   generic over the view (bound to `BaseView`) and build it from the client's `view_cls` class var.
   Endpoints come from the client's `endpoint`/`set_endpoint` class vars. The mixins also declare
   the companion class vars the unions are built from: `filter_cls`/`order_cls` (`ListMixin`),
   `filter_cls` (`CountMixin`), `full_params_cls` (`CreateMixin`, and `PutMixin` for the PUT it
   sends: one class var serves both), `params_cls` (`SetMixin`) and `partial_params_cls`
   (`BaseUpdateMixin`). `dispatch(models, mixins)` lists, for each mixin, the models inheriting it,
   directly or not. Clients without a mixin
   (`Metric`, `TimelineEvent`, `Platform`) follow the same client/view split.
3. **`centreon_mcp/components/`** — the MCP components, split by kind into two `FastMCP` sub-apps
   listed in `components/__init__.py` and mounted by `__main__.py`:
   - `components/tools/` — the MCP tools. `tools/__init__.py` builds the `tools` app and mounts one
     `FastMCP` sub-app per domain module (`configuration`, `monitoring`, `timeline`, `metric`).
     `monitoring` is a package: its `__init__.py` holds the resource/entity/status tools and mounts
     `monitoring/actions.py` (list, set and cancel monitoring actions).
     Every tool declares `auth=require_roles(Role.<LEVEL>)` — a convention nothing enforces, and a
     tool without it is open to every caller. An untagged component supports every Centreon API
     version; only one missing from some version declares `tags=` the versions it supports, written
     out (`tags={"26.10"}`), and `main()` hides it on the others. Tags are for tools appearing or
     disappearing as a whole; per-model differences between versions go through the unions.
   - `components/prompts/` — the MCP prompts. `prompts/__init__.py` builds the `prompts` app and
     mounts one `FastMCP` sub-app per module. `diagnosis` holds `host_diagnosis(host_name)`
     (`READER`), which returns a step-by-step plan that chains the
     read-only tools (`list_*`, `get_*`, `count_*`) into a "Describe, Understand, Act"
     diagnosis of a host. Prompts declare `require_roles` like tools do. Their text names tools,
     `model_type` values and filter fields, so renaming any of them means updating the prompt too.

   A new domain module goes in the matching sub-package and is mounted from its `__init__.py`, not
   from `components/__init__.py`.

`centreon_mcp/utils/request.py` is the single exit point to the Centreon API: resolves the
`Tenant` (passed explicitly, else `auth.plugin.tenant()` for the current request), builds
`{tenant.base_url}/{endpoint}` (every endpoint carries its API root: `api/latest/...` for the
legacy API, `api/...` for the API Platform family), sends `accept` as `Accept` (default
`application/json`; `application/ld+json` for an API Platform list total), `content_type` as
`Content-Type` when given (`application/merge-patch+json`, required by the API Platform PATCH) and
`tenant.token` as `X-AUTH-TOKEN` when there is one, logs a token-masked trace, and raises
`CentreonAPIError` on non-2xx. It does not read request headers: choosing the token, including
honouring a client-supplied `centreon-api-token` header, is the plugin's job in `tenant()`. The
shared `AsyncClient` has no `base_url`; every request uses an absolute URL.

### Pluggable authentication

`centreon_mcp/auth/` decides who may call which tool and which Centreon each request targets.

- Plugins subclass `AuthPlugin` (`auth/plugins/base.py`) and implement `provider()` (the FastMCP
  `AuthProvider`, or `None` for an unauthenticated server), `tenant()` (the `Tenant` — name,
  `base_url`, `api_token` — for the current request), `tenants()` (tenants known upfront, for the
  startup check) and `role(token)` (the user's `Role`). `tenants()` runs outside any HTTP request,
  where `get_http_headers()` returns `{}`.
- `role()` raises `AuthenticationError` (`auth/models.py`) to refuse an identity on purpose:
  `require_roles` denies the tool and logs one INFO line. Any other exception is a fault — FastMCP
  logs it as a warning with traceback and denies too. Never raise `AuthenticationError` for plugin
  misconfiguration, or the fault is logged as a routine refusal.
- `components()` is optional (default `[]`): `FastMCP` sub-apps the plugin mounts next to the
  built-in ones, for deployment-specific tools. They must declare `require_roles` themselves, and
  API version `tags` only when they do not support every version.
- Plugins are discovered through the `centreon_mcp.auth` entry-point group declared in
  `pyproject.toml`; `auth.load()` instantiates the one named by `CENTREON_AUTH_PLUGIN` into the
  module-level `auth.plugin`. A new plugin needs an entry-point line — and `uv sync` to register it.
- Each plugin owns its settings (own `BaseSettings` class, `CENTREON_` prefix); connection settings
  are no longer in the core `Settings`. A plugin subclasses `AuthPlugin[<Settings>]` and sets the
  `settings_cls` class var — omitting it raises `AttributeError` when `auth.load()` instantiates
  the plugin — and `AuthPlugin.__init__` loads it into `self.settings`, so a plugin overriding
  `__init__` must call `super().__init__()`. `lifespan` logs `self.settings` in full at startup, so
  plugin secrets must be typed `SecretStr`. `NoAuthPlugin` (`none`) serves a single Centreon from
  `CENTREON_BASE_URL`/`CENTREON_API_TOKEN` and grants `Role.ADMIN` to everyone; its `tenant()`
  prefers the `centreon-api-token` request header over `CENTREON_API_TOKEN`.
- `Role` is an ordered `IntEnum` (`NONE < READER < EDITOR < ADMIN`); `require_roles(level)` grants a
  tool when `role >= level`. Convention: `READER` for list/get/count tools, `EDITOR` for
  create/update and setting/cancelling monitoring actions, `ADMIN` for deletes and poller
  generate/reload.

### The discriminated-union tool pattern

Tools are deliberately few and wide rather than one-per-entity. `list_configurations`,
`create_configuration`, `set_monitoring_actions`, etc. take a `model_type` literal plus a
`filters`/`params`/`order` argument typed as an `Annotated[A | B | C, Field(discriminator="model_type")]`
union.

None of this typing is written by hand: the clients are the single source of truth. Each `types/`
package `__init__.py` backing a discriminated-union tool (`configuration`, `monitoring`,
`monitoring/actions`, `monitoring/status`) lists its models once, in its
`MODELS = dispatch([<models>], [<mixins>])` call, then derives in the same module:

- the `MODELS_MIXIN_{LIST,CREATE,UPDATE,DELETE,SET,COUNT}` dicts, keyed by `model_type` from the
  `dispatch` result for their mixin (`MODELS[BaseListMixin]`, …) — how a tool resolves the client
  class to call;
- the unions (`ConfigurationFilter`, `MonitoringActionParams`, …) from the clients' companion class
  vars, with `utils.base.union()`, and the output unions (`Configuration`, `Monitoring`, …) from
  their `view_cls`;
- the tools' `model_type` literals (`ConfigurationListModelType`, …) as `Literal[tuple(mapping)]`.

The models order given to `dispatch` is the order of the `model_type` enums MCP clients see:
alphabetical for `configuration`, append-only elsewhere so existing enums keep their order.
mypy cannot follow unions built at runtime: each module declares a `TYPE_CHECKING` fallback to the
base class (`BaseFilter`, `BaseParams`, …) and `str` for the literals.

Two consequences to respect:

- `model_type` is duplicated: the client's `model_type` class var keys the `MODELS_MIXIN_*` dicts
  and the tool literals, while each companion's `model_type` field discriminates the union. They
  must stay identical. The unions hold the views and
  payloads; the `MODELS_MIXIN_*` dicts hold the clients.
- Because Pydantic only validates that the payload is *one of* the union members, the tool must
  cross-check it against the selected `model_type`. Every tool calls `.check(model_type)` on its
  params/filters/order (`BaseParams.check` and friends in `utils/base.py`) before dispatching. Skip
  it and a caller can pass `host` filters to a `service_group` list.

Filters serialise into Centreon's `search` query syntax via `serialization_alias` strings of the form
`"<field> <operator>"` (e.g. `serialization_alias="name $eq"`); `BaseFilter.conditions` splits them
back apart and `BaseFilter.join` ORs multiple filters together. String fields use `$lk`: values are
sent as given, so they match exactly unless the caller adds `%` wildcards. `BaseFilter` appends a
LIKE hint (`LIKE_OPERATORS`) to the description of every `$lk`/`$nk` field, the tools' `filters`
parameter carries the full rule via `FILTERS_FIELD`, and `extra="forbid"` rejects unknown fields
instead of silently dropping the condition.

`PutMixin.update` implements partial update on a PUT-only API: it GETs the current entity, merges the
partial params over it, and PUTs the result — hence the `full_params_cls` class var. Use
`PatchMixin` where the API genuinely supports PATCH.

Bulk operations (`delete`, poller generate/reload) fan out with `asyncio.gather(..., return_exceptions=True)`
and return `dict[int, bool | BaseException]` — they never raise for an individual failure.

## Adding support for a new entity

The repeated shape of most recent commits. Using `types/configuration/host_category.py` as the
reference:

1. New module in `types/configuration/` (or `types/monitoring/`) with a `DESCRIPTION` dict of field
   docs, then `<Entity>Order`, `<Entity>Filter`, `<Entity>BaseParams` →
   `<Entity>PartialParams`/`<Entity>FullParams`, the `<Entity>View` data model (`BaseView`, fields
   only, no docstring: it would become the output schema description), and the `<Entity>` client
   composing its mixins with `endpoint`, `model_type`, `view_cls` and the companion class vars its
   mixins declare (`filter_cls`, `order_cls`, `full_params_cls`, `partial_params_cls`, or
   `params_cls` for `SetMixin`). Lay them out in three blank-line-separated groups: `endpoint`
   (and `set_endpoint`), then `model_type`, then the companions in the order `view_cls`,
   `order_cls`, `filter_cls`, `full_params_cls` (or `params_cls`), `partial_params_cls`. A missing
   companion raises `AttributeError` when the package is imported, since its unions are built at
   import time. Action-only clients (`Check`, `Comment`) have no view.
2. Add the client to the models list of the package `__init__.py`'s `MODELS = dispatch(...)` call:
   in alphabetical order for `configuration`, appended elsewhere so existing enum order does not
   change. The mappings, unions and tool literals follow from its mixins: `monitoring_server`, for
   instance, is listable but not creatable because it only inherits `ListMixin`.
3. Update the tools' docstrings listing the entities. A brand-new tool must also declare
   `auth=require_roles(Role.<LEVEL>)` following the role convention above, and `tags=` the API
   versions it supports only when it does not support them all.
4. Extend the `@pytest.mark.parametrize` tables in `tests/types/`, next to the entity
   (`configuration/mixins/test_v<api_version>.py` for configuration, the `test_mixins.py` of the
   entity's `monitoring/` package elsewhere) and the tool tests in `tests/components/tools/`;
   update `TOOLS.md` (or `PROMPTS.md` for prompts) and the README feature list if tool surface or
   capabilities changed.

### Models differing between Centreon API versions

A model differing between versions is a package; `types/configuration/host/` is the reference:

```
host/
├── __init__.py   # exports the client (Host) matching settings.api_version
├── v25_10.py     # DESCRIPTION, Filter, Order, Params, View and client for 25.10
└── v26_10.py     # its own full set for 26.10, written from the 26.10 API reference
```

- Each version module is self-contained: it imports nothing from another version and declares
  its own `DESCRIPTION`, companions, view and client, shaped as that version's API reference.
  Only `model_type` must stay the same across versions, so the discriminator does not change.
  Companion shapes may differ: the 26.10 `HostFullParams`/`HostPartialParams` are the nested API
  Platform POST/PATCH bodies.
- The client may differ too: `endpoint`, mixins. A client on the API Platform family (`api/...`)
  takes its mixins from `utils/mixins/v26_10.py`.
- `__init__.py` imports `v<api_version>` with `importlib` and exposes only its client as the
  module-level `Host`; tests import the companions from the version module. Every
  `Settings.api_version` value has its module: one unchanged from the previous version
  re-exports it (`from .v26_10 import *`).
- The registry `__init__.py` keeps a single `MODELS = dispatch([...])` over the exported clients:
  a version client without a mixin drops out of that mixin's enum and union, as long as another
  client still has that mixin (`union()` and `Literal[tuple(...)]` cannot be built empty).

`DESCRIPTION` dict entries are the descriptions the LLM client sees — they are the tool's real
documentation, so write them for a model that has never seen Centreon (see `time_period.py` for
format-heavy fields).

## Testing conventions

- `asyncio_mode = "auto"` — async tests need no marker.
- `tests/conftest.py` stuffs fake credentials into `os.environ` at import time; do not rely on a real
  `.env` in tests.
- Mixin tests are shared abstract bases in `tests/utils/mixins/` (`__test__ = False`), one
  module per API version as the mixins: `v25_10.py`, and `v26_10.py`, which re-exports the 25.10
  create and delete bases and declares its own list (single filter, sorting refused) and patch
  bases. They are subclassed per domain with `__test__ = True` and a `@pytest.mark.parametrize`
  table supplying `model` (the client class)/`endpoint`/`params`. Adding an entity means adding
  rows, not new test logic. The tables live in `tests/types/`, mirroring `centreon_mcp/types/`:
  configuration tables are split by API version under `tests/types/configuration/mixins/`
  (`test_v25_10.py`, `test_v26_10.py`), each subclassing the bases of its version; monitoring
  tables sit in the `test_mixins.py` of `tests/types/monitoring/`, `monitoring/actions/` and
  `monitoring/status/`. They import the bases as `utils.mixins.v<api_version>` (`tests/` is
  on the import path). Those `tests/types/` sub-folders are packages (`__init__.py`) so the
  `test_mixins.py` files do not collide; `tests/types/` itself is not, or it would shadow the
  standard library `types`.
- Everything is mocked at the `request` of the mixin module sending it
  (`centreon_mcp.utils.mixins.base`, `.v25_10` or `.v26_10`) or at the component's client method —
  no test hits the network. Component tests also patch the module `logger`.
- Code that reaches `auth.plugin` (e.g. `utils/request.py`) is tested by patching the module's
  `auth` import (`patch("centreon_mcp.utils.request.auth")`) and stubbing `plugin.tenant` with an
  `AsyncMock` returning a `Tenant`; plugins themselves are tested under `tests/auth/`.
- Coverage sits at ~99%; CI runs `coverage report` after the suite.

## Conventions

- Conventional Commits with a component scope: `feat(configuration):`, `feat(monitoring):`,
  `refactor(monitoring):`, `docs:`, `chore(deps):`, `build(deps):`.
- Main branch is `develop`; PRs target it. CI runs ruff + pytest/coverage, dependency analysis, and
  gitleaks; GitHub Actions must be SHA-pinned.
- `.githooks/` holds pre-commit/pre-push dispatchers that run `gitleaks`. Never bypass them.
- File naming in `types/` is mostly snake_case (`host_group.py`) with one legacy exception
  (`monitoring/servicegroup.py`) — follow snake_case for new modules.
