---
name: architecture-map
description: Answer "who calls whom", "who owns this data" and "which service is responsible" from evidence - routes, HTTP clients, event publishers and consumers, database connections - and keep a living map and a cross-service glossary. Use when tracing a request across services, deciding where a feature or fix belongs, finding every consumer of an endpoint or event, or when the same concept has different names (or the same name means different things) in different services.
---

# Architecture map

**Never conclude a relationship between two services from one side only.** A
route proves that something can be called, not who calls it; a client proves
an intent to call, not that the route still exists. Agents that answer from
memory or from one repo send people to the wrong service, query the wrong
table with the right-looking id, and miss the consumer that breaks. This skill
builds every claim from both ends and writes it down so the next question
starts from evidence.

## Method

### 1. Frame the question as an edge or an owner

Rewrite the question as one of:

| Question | Form |
|---|---|
| Who calls this? | Find all callers of endpoint or event E |
| What does this call? | Find all outbound calls from component C |
| Who owns this data? | Find the single writer of table or entity T |
| Where does this belong? | Find the owner of the data the rule depends on |

Done when the question names one endpoint, event, table or rule.

### 2. Collect evidence from both ends

For each edge, find the provider side and the consumer side. One side alone is
a hypothesis.

| Edge type | Provider evidence | Consumer evidence |
|---|---|---|
| HTTP or RPC | Route or handler definition | Client call with the path or method name, and the base URL config that points to the provider |
| Event or queue | Publisher and the event or topic name | Consumer or listener bound to the same name, and its queue binding |
| Shared database | Schema or migration in the owning repo | Connection config and models in the reading repo |
| Read replica or cache | The source of truth | Every reader, and whether any of them writes |
| Scheduled job | Job definition and schedule | What it reads and writes |

- Search every repo, not only the one you are in. Search for the literal
  route, event class, topic or table name.
- Check config, not just code: the base URL or connection host decides where a
  call really goes. A misconfigured host makes a correct client talk to the
  wrong database.
- Record the search you ran and the count of hits, so a "no consumers" answer
  can be checked.

### 3. Decide ownership

- The owner is the single service that writes the data. Readers use a replica,
  an API, or an event.
- Two writers for the same state is a finding, not an answer. Report it.
- A business rule belongs with the data it depends on. A rule in a caller gives
  a different result through another entry point.
- Responsibility for a fix or feature follows ownership, not "where it is
  quickest to change".

### 4. Resolve naming before you query

The same concept often has a different name in each service, and the same name
can mean different things.

- Before passing an id between services, find out which system issued it.
  Local primary keys in different services collide: id 42 in one database is a
  different customer from id 42 in another.
- Prefer a stable business key (customer number, order number) when joining
  across services.
- Watch for tables with similar names and different meanings, and for a column
  called `customer_id` that points to another service's id, not the local one.
- Note automatic transformations at boundaries (snake case to camel case,
  envelope wrapping) that make the same field look different on each side.

### 5. Write it into the map

Keep two living documents beside the code (paths are up to the team):

- **Map**: services and their call direction, each edge with its type and
  evidence location, data ownership per store, and known wrong intuitions
  ("tags look like they live in the CRM service; they live in the segmentation
  service").
- **Glossary**: one row per concept, one column per service, with the name used
  in each and the issuing system for every id.

Add the date and the evidence for each entry. When an answer contradicts the
map, verify both and fix the map in the same change.

### 6. Answer with evidence and limits

State the answer, then for each edge the provider and consumer locations, then
what you could not check (a repo you could not read, runtime config you could
not see). "No consumer found" must list where you searched.

## Anti-patterns

- Answering from the map without checking it is current. The map is a starting
  point; the code and config are the source.
- Concluding "nobody uses this event" after searching one repo.
- Reading a route table and calling it a call graph. It lists entry points, not
  callers.
- Joining across services on a numeric id without knowing which system issued
  it. You get a real row for the wrong customer.
- Accepting a second writer because it was faster to add there.

## Rubric link

Raises **Context Engineering**, and personal **Architectural Judgment**.
Evidence for a 3: a map and glossary in the repo with dated, sourced entries;
answers that cite both ends of every edge; and one case where the map was
corrected after the code contradicted it.

## Checklist

- [ ] The question is reduced to one endpoint, event, table or rule
- [ ] Every edge has provider and consumer evidence, across all repos
- [ ] Config was checked for where calls and connections really go
- [ ] The owner is the single writer; extra writers are reported
- [ ] Ids passed between services are traced to their issuing system
- [ ] The map and glossary were updated with date and evidence
- [ ] Unchecked areas are named in the answer
