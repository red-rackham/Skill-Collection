# C4-style diagrams with Mermaid

Use **C4 semantics** (context → container → component; persons, systems, containers,
external systems, boundaries) drawn with **Mermaid flowcharts** plus a fixed set of
class styles. Mermaid's native `C4Context` syntax is still experimental and lays out
poorly (overlapping boxes, no auto-layout control), so the flowchart form is used
instead — it renders reliably and still reads as C4.

Flows use Mermaid `sequenceDiagram`.

## Embedding

Put each diagram in a `<pre class="mermaid">` inside a `<figure>`, with a caption:

```html
<figure>
<pre class="mermaid">
flowchart LR
  ...
</pre>
<figcaption>C4 container view — what gets deployed and how the parts talk.</figcaption>
</figure>
```

The browser hands Mermaid the *text content* of the `<pre>`, so HTML rules apply:

- A literal `<` must be written as `&lt;` (e.g. generic types `List&lt;Alert&gt;`).
  `-->`, `->>` and `>` are fine.
- Line breaks inside labels: `<br/>` (Mermaid handles it).
- Quote any label containing `( ) [ ] { } : ; , #` or `/`: `api["api (Django)"]`.
- Node IDs: plain `snake_case` words, no spaces, no dashes, no reserved words
  (`end`, `graph`, `subgraph`, `class`, `style`, `click`). Use `end_` if needed.

## Class definitions (paste into every C4 flowchart)

```
classDef person fill:#08427b,stroke:#052e56,color:#fff
classDef system fill:#1168bd,stroke:#0b4884,color:#fff
classDef container fill:#438dd5,stroke:#3c7fc0,color:#fff
classDef component fill:#85bbf0,stroke:#5d9bd5,color:#000
classDef external fill:#8a8a8a,stroke:#6b6b6b,color:#fff
classDef store fill:#438dd5,stroke:#3c7fc0,color:#fff
classDef boundary fill:none,stroke:#888,stroke-dasharray:6 4
```

Apply `boundary` to every subgraph (`class cdp boundary`) — otherwise Mermaid fills it
with a theme color and it reads like a node instead of a C4 boundary.

Node shapes: person `(["Name<br/><small>role</small>"])`, system/container/component
`["Name<br/><small>[tech]</small><br/>responsibility"]`, data store `[("Name<br/><small>[Postgres]</small>")]`,
queue `[["Name<br/><small>[RabbitMQ]</small>"]]`.

Boundaries are subgraphs; edges are labeled with **what** and **how**
(`-- "submits alerts<br/>HTTPS/JSON" -->`). Use dashed edges `-.->` for async/optional.

## Context view

```
flowchart LR
  analyst(["Analyst<br/><small>SOC user</small>"]):::person
  sensor(["EDR sensor<br/><small>machine client</small>"]):::person
  subgraph sys_boundary [" "]
    cdp["CDP platform<br/><small>[software system]</small><br/>collects and enriches alerts"]:::system
  end
  idp["Zitadel<br/><small>[external IdP]</small>"]:::external
  s3["S3<br/><small>[object storage]</small>"]:::external

  analyst -- "views alerts<br/>HTTPS" --> cdp
  sensor -- "posts alerts<br/>HTTPS/JSON + JWT" --> cdp
  cdp -- "validates tokens<br/>OIDC/JWKS" --> idp
  cdp -. "backups" .-> s3

  class sys_boundary boundary
  classDef boundary fill:none,stroke:#888,stroke-dasharray:6 4
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef system fill:#1168bd,stroke:#0b4884,color:#fff
  classDef external fill:#8a8a8a,stroke:#6b6b6b,color:#fff
```

## Container view

```
flowchart LR
  sensor(["EDR sensor"]):::person
  subgraph cdp ["CDP platform"]
    api["api<br/><small>[Django/DRF]</small><br/>REST API"]:::container
    worker["worker<br/><small>[Celery]</small><br/>enrichment jobs"]:::container
    beat["beat<br/><small>[Celery beat]</small><br/>schedules"]:::container
    db[("Postgres<br/><small>[CNPG]</small>")]:::store
    mq[["RabbitMQ<br/><small>queue: ig</small>"]]:::store
  end
  ti["Threat-intel API"]:::external

  sensor -- "POST /api/v1/alerts" --> api
  api -- "SQL" --> db
  api -. "enqueue task<br/>AMQP" .-> mq
  beat -. "periodic tasks" .-> mq
  mq -. "consume" .-> worker
  worker -- "SQL" --> db
  worker -- "HTTPS" --> ti

  class cdp boundary
  classDef boundary fill:none,stroke:#888,stroke-dasharray:6 4
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef container fill:#438dd5,stroke:#3c7fc0,color:#fff
  classDef store fill:#438dd5,stroke:#3c7fc0,color:#fff
  classDef external fill:#8a8a8a,stroke:#6b6b6b,color:#fff
```

## Sequence view (flows)

Participants in container order; label messages with the function or endpoint, and put
`path:line` in the hop list below the diagram rather than in the diagram (keeps it
readable). Use `Note over` for validation/authz points — those are what the user cares
about most.

```
sequenceDiagram
  autonumber
  participant S as Sensor
  participant A as api
  participant D as Postgres
  participant Q as RabbitMQ
  participant W as worker
  S->>A: POST /api/v1/alerts (JWT)
  Note over A: AuthMiddleware verifies JWT
  A->>A: AlertSerializer.is_valid()
  A->>D: INSERT alert
  A-)Q: enrich_alert.delay(id)
  A-->>S: 201 Created
  Q-)W: enrich_alert(id)
  W->>D: UPDATE alert SET enrichment
```

## Size guidance

- Context: ≤ 10 nodes. Container: ≤ 15 nodes. If more, group into boundaries or split
  into two diagrams — a diagram nobody can read teaches nothing.
- Sequence: ≤ 15 messages; collapse internal calls inside one container into one
  self-message.
- Only draw what you verified. Inferred edges get a dashed line and "(inferred)" in the
  label.
