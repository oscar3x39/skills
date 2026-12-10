# Security pass

Run this pass in `self` and `pr` mode when the diff touches any trigger below.
It uses the same rule as the rest of the review: a finding names the request
or input that exploits it, who can send it, the damage, and the line.
"This looks insecure" is not a finding.

## Triggers

Run the pass if the change does any of these:

- Adds or changes a route, handler, job or consumer that takes outside input
- Touches login, sessions, tokens, roles or any "can this user do this" check
- Builds SQL, a shell command, a file path, a URL, a template or a regex from input
- Parses uploads, archives, XML, YAML or serialized objects
- Reads, stores, logs or returns secrets, tokens or personal data
- Changes CORS, cookies, security headers, TLS or crypto settings
- Adds or upgrades a dependency (also run supply-chain-audit)

No trigger: write "security pass: not triggered" in the review and move on.

## 1. Trace the input

Pick each new entry point. Follow one value from where it enters to where it
is used. Write the path as `entry → checks → sink`. Most real findings are a
sink that the input reaches with no check on the way.

| Sink | Safe form | Finding |
|---|---|---|
| SQL | Parameters or the ORM's bound queries | Input concatenated or interpolated into SQL, including `ORDER BY` and column names |
| Shell | Argument list, no shell | Input inside a string passed to a shell |
| File path | Resolved and checked inside an allowed root | `../` reaches outside the root; user picks the file name on disk |
| Outbound URL | Allow-list of hosts; internal ranges blocked after DNS resolution | Server fetches any URL the user gives (SSRF), including redirects |
| HTML or template | Framework auto-escaping left on | Escaping turned off, or raw HTML built from input |
| Deserializer | Plain data formats; safe loaders | Native object deserialization or an unsafe YAML/XML loader on input |
| Redirect | Relative paths or an allow-list | Redirect target taken from a query parameter |

## 2. Check who may do it

For every new or changed action ask: who may call it, and where is that
enforced?

- **Authentication**: the route sits behind the same guard as its neighbours.
  A new route that skips it is blocking.
- **Authorization on the object**: loading `/orders/{id}` checks that this
  user owns or may see order `id`, not only that someone is logged in.
  Try the request with another user's id in your head, and in a test if you can.
- **Mass assignment**: the handler copies only named fields. A field such as
  `role`, `owner_id` or `price` cannot be set from the request body.
- **State checks**: a step that should happen once (refund, redeem, confirm)
  is guarded against replay and against two requests at the same time.

## 3. Check secrets and data

- No secret, token or key in the diff, in test fixtures, or in example config.
  One found: treat it as leaked. It must be rotated, not just removed, because
  history keeps it.
- Logs and error responses carry no tokens, passwords or full personal data.
  Stack traces do not reach the client in production.
- Responses return only fields the caller may see. Serializing the whole model
  is a finding when the model has internal fields.
- Crypto uses the platform's library with current defaults. Hand-written
  hashing, fixed IVs, MD5 or SHA-1 for passwords, or `verify=False` on TLS are
  findings.

## 4. Grade

Use the grading in the SKILL.md, plus one question: who can send the input?

| Who can reach it | Severity |
|---|---|
| Anyone on the internet, no login | Blocking |
| Any logged-in user, against another user's data | Blocking |
| Only an admin or an internal caller | Should fix, unless it crosses tenants or leaks secrets |
| Not reachable from any entry point today | Optional, with the path that would make it reachable |

## 5. Report without publishing the exploit

- A blocking security finding in a public repository goes to the maintainers
  privately (a private security advisory or the project's security contact),
  not into a public PR comment.
- In the review, give the location, who can reach it and the fix direction.
  Leave the working payload out of anything public.
- If the hole is already deployed, it is an incident as well as a review
  finding: tell the owner of the service today.
