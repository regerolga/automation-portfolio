---
name: make-patterns
description: Engineering notes for building and operating Make.com scenarios from a chat agent over the Make MCP tools - scenario lifecycle, scheduling windows, operations budgeting, Google Sheets API calls, Data Store dedup, iterators, filters, webhook chaining, HTTP/ATS polling, Google Docs templating, Gmail drafts and why a green SUCCESS proves nothing. Load before creating, editing, running or debugging any Make scenario.
---

# Make patterns

This is a tool layer, not a task layer. It covers **how** to get Make to read a source, write
a row, build a document or call another scenario, and which places break silently. **What**
to write and why belongs to the task skill (reporting, changelog, lead routing).

The main point, and the reason this skill exists: **in Make, failure almost never looks like
an error.** A run returns `SUCCESS`, the execution detail returns only a status, and nothing
was written. So every section ends with how to check the result against the target.

**Tool names** are those of the Make connector as of December 2026 (`scenario_get`,
`scenario_patch`, `module_spec`). Earlier versions used `scenarios_get`, `scenarios_update`,
`app-module_get`. If a name here doesn't exist in your session, list the tools and take the
closest one. Many traps below were found on the earlier version and belong to Make itself, not
to the connector.

## 1. Before touching a module: read its spec

- **Call `module_spec` first (`schemas: true` when you are about to write), then look at
  existing scenarios.** It returns the exact field names. That is more reliable than copying
  from a neighbouring scenario. Module names come from `app_find`. If the spec isn't available,
  a working scenario (`scenario_get`, `scenario_module_get`) is the fallback.
- **The connection parameter name depends on the app.** Most Google apps, Gmail and Telegram
  keep the connection in `parameters.__IMTCONN__`. **`google-drive` calls it
  `parameters.account`.** With the wrong name the module fails with
  `TypeError: Cannot read properties of undefined (reading 'accessToken')`. That reads like an
  expired token or missing rights, so people go fix permissions. Treat an `accessToken` error
  as a wrong parameter name first.
- **Compare field names literally.** The Data Store `ExistRecord` module outputs a field named
  `exist`; "Exists" is only the UI label. A filter `{{3.exists}} != "true"` reads a field that
  doesn't exist, it resolves to an empty string, the condition is always true, and every item
  passes as new. That produced weeks of duplicate rows, and the first "fix" changed the dedup
  key, which was fine all along. Rule: any filter of the form "field != value" on an unchecked
  field name is effectively switched off.

## 2. Scenario lifecycle

The order is always: **`scenario_activate` → `scenario_run` → check the result →
`scenario_deactivate`** (for one-off and on-demand scenarios).

- An inactive scenario won't run ("Scenario is not activated"). New scenarios are created
  inactive.
- The same scenario can't run twice at once ("Scenario is already being executed"). Activation
  of a scheduled scenario can itself trigger a run, so `scenario_run` right after
  `scenario_activate` often returns this. Wait and read `scenario_execution_list`; don't retry.
- **A 502 from the transport in response to `scenario_run` doesn't mean the run didn't
  happen.** It usually already started. Check `scenario_execution_list` instead of running again, or
  you get a double insert.
- **Edit with `scenario_patch`, operation by operation.** It needs the `lastEdit` value from a
  fresh `scenario_get` and refuses the edit if someone changed the scenario in between. Either
  every operation is saved or none is, and modules you don't mention stay untouched.
- **`module_config_set` replaces a whole domain** (`parameters`, `mapper`). Read the current one
  with `scenario_module_get` and send it back complete, or the fields you left out are gone.
- **Check after every edit that the scenario is still active** if it is meant to stay
  scheduled. The earlier update call switched it off silently.
- **Change the schedule with its own operation**, `scheduling_set`.
- **Deactivate one-off scenarios after a successful run.** A second run inserts the row again;
  this is the most common source of duplicates.
- **Reuse one-off scenarios instead of multiplying them.** A "scratch" scenario holds the
  content of its last task in the mapper; a new task is a `scenario_patch` with a new body
  **and a new scenario name** (`name_set`), otherwise the list shows a stale name and nobody knows what's
  inside.
- **Scenario name: max 120 characters**, or validation rejects the update.

### Long calls get cut off

**A call from a chat agent was cut off at roughly 17,000 characters.** It arrives truncated and
is rejected as invalid JSON. The symptom misleads: it looks like a syntax error in the body, not
a length limit. Patching single modules mostly avoids it; creating a large scenario in one call
can still hit it. Create the trigger and the first modules, then add the rest in patches. If one
module alone is too long:

- shrink the blueprint by collapsing dozens of similar filter conditions into one `replace`
  chain with a marker (section 7);
- split the loop into two scenarios with the same architecture and stagger them in time.
  If you do, **any shared filter must be changed in both**; they drift apart otherwise.

When diagnosing a failure, change one thing at a time: two simultaneous "fixes" can introduce
a second fault and mask the first. Tuning filters on a working pipeline is different; several
filter tweaks can ship in one blueprint because the effect is visible in operations and output.

## 3. Scheduling

- **"Once a day at a fixed time" = `{"type": "daily", "time": "06:00"}`.** An interval
  (`type: indefinitely`) runs around the clock and is anchored to the moment the scenario was
  last saved, not to a clock time. Older scenarios may use an interval of 900 plus a one-minute
  `restrict` window for the same purpose; that is not a mistake.
- Make schedules run in the organisation's local time zone. If a downstream job is scheduled
  elsewhere (a cron task, an agent routine), pin that one to the same named time zone, or the
  two drift apart at the daylight-saving switch.
- **Order producers before consumers.** If a scan feeds a daily review, the scan runs first.
  When a scan ran after the review, every finding waited almost a day for evaluation.
- **Weekday-only branches without a second scenario:** put a router in front of the extra
  branch with the filter `{{formatDate(now; "dddd")}}` equals `Monday`. The branch costs
  operations only on that day. Useful for slow-moving sources that don't need a daily poll.

## 4. Operations budget

Check before extending any loop: `organization_get` → `license.operations` (limit),
`operations` (used), `nextReset`, `autoPurchasingActivated`. With auto-purchase on, overruns
don't stop scenarios; they get billed silently.

**Write the operations formula for every looping scenario.** The flow shape is fixed, so the
count in `scenario_execution_list` is the best diagnostic you have. For a typical "list of sources →
HTTP → iterate results → dedup → write" scenario:

```
ops = 1          (feeder over the source list)
    + 2 x F      F = sources (HTTP request + inner feeder)
    + 1 x R      R = items that passed the relevance filter (ExistRecord)
    + 2 x N      N = of those, new ones (addRow + AddRecord)
```

| Observation | Meaning | Where to look |
|---|---|---|
| Noticeably below `1 + 2F` | some sources don't answer (404 goes into Ignore silently) | probe the endpoints (section 9) |
| Exactly `1 + 2F` | the filter lets nothing through | the filter expression: on a syntax error Make returns literal text and `contain MARKER` is false |
| Sharply above normal | the filter stopped cutting, or dedup isn't read | field name `exist`, filter placement |
| Normal, no new rows | nothing new today | nothing |
| `BundleValidationError` on the first bundle | a mapper parameter is empty or wrong | `module_spec`, then `scenario_execution_module_get` for the real input |

Record reference values for each scenario (an idle run count). R drifts by a few units day to
day; that's normal. N can't be recovered exactly from the count; confirm in the target sheet.

Rough planning numbers: about 3 operations per polled source per run, plus about 5 per item
that passes the filter. Moving a scenario from two runs a day to one halves its cost; the
first thing to cut when the budget is tight.

## 5. Google Sheets through `makeAPICall`

If the chat agent's Drive connector can only read sheets, writing goes through Make's
`google-sheets:makeAPICall`.

**Write in place, by row key.** A full rewrite (clear the whole range, then write) run twice in
a row isn't a duplicate, it's data loss: the second run wipes the first. A single
`values:batchUpdate` can set any number of separate cells in one call, so you don't need
`filterRows` or dozens of `updateCell` modules.

### `makeAPICall` traps

1. The base URL already includes **`/v4`**. Paths start with `/spreadsheets/...`, or you get a
   404 on `/v4/v4/...`.
2. `body` must be a **JSON string**, not an object. An object gives "Invalid JSON payload
   received. Unexpected token. [object Object]".
3. `makeAPICall` doesn't treat HTTP 404 as a scenario error. A deleted sheet still gives a
   green run.
4. `values:batchUpdate` fails the **whole** request if one `values` block has more rows than
   its range.
5. Insert a row mid-sheet: `spreadsheets:batchUpdate` with `insertDimension`
   (`inheritFromBefore: true`) plus `pasteData` (`PASTE_VALUES`, tab delimiter) in **one**
   call. That keeps the neighbouring row's formatting.
6. New tab: `spreadsheets:batchUpdate` with `addSheet`; headers in a separate
   `values:batchUpdate` call, because `addSheet` takes no values.
7. Anything that addresses a tab (`updateSheetProperties`, `deleteDimension`, `repeatCell`)
   needs the real numeric `sheetId`. `sheetId: 0` fails with "No sheet with id: 0" unless the
   tab really is the first one ever created.
8. Fix a single bad cell: `PUT /spreadsheets/{id}/values/{tab}!H10?valueInputOption=RAW` with
   `{"values":[["corrected text"]]}`. `RAW` stops the value being re-parsed as a formula.

### `batchUpdate` vs `deleteDimension`

- `values:batchUpdate` changes values only and leaves formatting, validation and conditional
  formatting alone. Use it for routine writes.
- `deleteDimension` (inside `spreadsheets:batchUpdate`) removes physical rows. Use it only to
  clean up a bad row, never as part of a routine "clear and rewrite", or formatting,
  dropdowns and formulas that reference row numbers break.
- `google-sheets:deleteRow` needs the numeric gid, not the tab name. Getting it by expression
  from `GET /spreadsheets/{id}?fields=sheets.properties` works when you index by position
  (`{{1.body.sheets[N].properties.sheetId}}`). Filtering that array by tab title with `map()`
  can return empty silently (it did with non-ASCII titles), and the next request falls apart
  with "Unknown name "": Root element must be a message". When in doubt, open the sheet in a
  browser and take `gid` from the URL.

### `addRow` traps

- `valueInputOption` is **required**; without it you get 400 INVALID_ARGUMENT.
- With `USER_ENTERED`, a value starting with `+`, `=`, `-` or `@` is parsed as a formula and
  lands as `#ERROR!`. Write "Up 2-4" rather than "+2-4", in every column.
- `addRow` doesn't create the tab: "Unable to parse range: 'X'!A1". The tab must exist.
- New Google Sheets created via the Drive API often have a first tab called `Untitled`, not
  `Sheet1`. Check with file metadata before wiring the range.

### Dates

`{{formatDate(now; "YYYY-MM-DD")}}` with `USER_ENTERED` is stored as a date serial and shows as
`46287` in an unformatted column. Fix once per column:

```
{"requests":[{"repeatCell":{"range":{"sheetId":<gid>,"startRowIndex":1,"startColumnIndex":<N>,"endColumnIndex":<N+1>},"cell":{"userEnteredFormat":{"numberFormat":{"type":"DATE","pattern":"yyyy-mm-dd"}}},"fields":"userEnteredFormat.numberFormat"}}]}
```

### Column ownership

When several processes write to one sheet, give each its own column block and write only
there (scans write A:L, the scoring step writes M:N, and so on). New columns go on the right.
A column inserted in the middle shifts every fixed range and breaks both reads and writes
without an error.

### Reading a large sheet back

A Drive "read file" call often returns only a sample (the first ~9 rows per tab, long cells
truncated). Don't reason from the sample. Use **Drive `download_file_content` with
`exportMimeType: "text/csv"`**: the response comes back base64, save it to a file and parse
locally (`base64.b64decode` → `csv.reader`, set `csv.field_size_limit(10**7)` or long notes
crash it). Limitation: CSV export returns **only the first tab**.

Cheap row count without reading the tab: the sheet sample includes a `Table Range` line per
tab (e.g. `A1:F39`). The last row number is the number of rows written, which is enough for a
simple run lock ("was today's run logged?").

## 6. Iterators, feeders and data shapes

- **Source lists as one string.** `BasicFeeder` over `{{split("<name>|<url>;<name>|<url>"; ";")}}`,
  then `{{get(split(2.value; "|"); 2)}}` for the URL. Pick a separator that can't appear in the
  data (`;;` if names contain semicolons). Editing the string in the blueprint is the only way
  to add a source; a "sources" tab that nothing reads is documentation, not configuration.
  Items written only into such a tab are not monitored by anything.
- **Double `data` wrapping.** Some APIs return `{"data": [...]}` and the HTTP module puts the
  parsed body into its own `data` field, so the array ends up in `1.data.data`. Defensive
  mapping: `{{ifempty(1.data.data; 1.data)}}`.
- **Mixed response shapes in one loop:** `{{ifempty(3.data.jobs; 3.data)}}` reads both
  `{jobs: [...]}` and a bare array. A `{content: [...]}` shape is **not** read by it; give such
  sources their own branch.
- The inner feeder over an empty or unreadable array produces no bundles, and the downstream
  modules simply don't run. No error, nothing in the log; only the operation count shows it.

## 7. Filters

- **`replace()` without a regex replaces only the first occurrence.** For a global replace use
  the `"/-/g"` form.
- **Collapse many conditions into one with a marker:**

  ```
  {{replace(replace(lower(<field>); "/junior/g"; "ZZBAD"); "/trainee/g"; "ZZBAD")}}   notcontain   ZZBAD
  ```

  Same for an allow-list, with `contain` and a marker like `TITLEOK`. Pick markers that can't
  occur in the data (`ZZBAD`, `ZZGEO`, `TITLEOK`), not short ones like `OK`.
- **OR inside AND:** write a second `{{...}}` expression in the same filter field that emits
  the marker (`{{if(2.remote; "GEOOK"; "")}}`), rather than concatenating strings inside one
  expression.
- **Failure is safe.** On a bad expression Make returns literal text, so `contain MARKER`
  becomes false: the filter stops letting things through rather than letting everything
  through. You can rely on that when judging the risk of editing a live filter.
- **Substring exclusions eat legitimate values.** Excluding `intern` silently killed every
  "International ..." title. Use `internship` and `intern,`, and check every new exclusion for
  words that contain it.
- Normalise before matching: lowercase, hyphens to spaces (`replace(x; "/-/g"; " ")`).
- To exclude a value that would otherwise pass via a broad allow-word, put it on the deny
  list, not just off the allow list. "United Kingdom (Remote)" passes on "remote" otherwise.
- **Put the relevance filter before the dedup lookup** (on the route into `ExistRecord`), so
  irrelevant items never touch the Data Store and don't cost a lookup.

## 8. Data Store dedup

- Pattern: `ExistRecord` (key) → write (filter `{{N.exist}}` != `true`) → `AddRecord` **last**.
  An item is marked "seen" only after its row is written. A failed write gives a duplicate on
  the next run, not a lost item. That trade-off is intentional.
- Key: a normalised composite (`lower(company)|lower(title)|lower(location)`) survives URL
  changes better than the URL.
- A Data Store with `datastructureId: null` rejects an explicit `data: {}` in the mapper
  ("Unknown field 'data'"). Pass only `key` (and `overwrite`).
- **`data_store_record_list` returns 50 records per call, oldest first, with `offset` but no
  filter or sort.** Call it once for `total`, then with `offset: total - 50` for the latest. For
  probes, create a fresh store per pass (`data_store_create`); for proof of writes, read the
  target sheet.

## 9. HTTP polling and probing unknown endpoints

Don't add endpoints on a guess: a dead one costs operations on every run, for months.

Probe with a one-off three-module scenario: a feeder with `Name|url` → `http:ActionSendData`
with `parseResponse: false` and an `Ignore` error handler → `datastore:AddRecord` with the key
`{{name}} :: {{statusCode}} :: len{{length(data)}} :: {{substring(data; 0; 50)}}`. Read the
results with `data_store_record_list`.

- With `parseResponse: true` a 404 isn't an error, and `length()` of the parsed body works as
  a sentinel (a not-found body has a small fixed length per provider). That's indirect; a
  second pass with `statusCode` is more reliable.
- **Some providers return false 404s under a fast burst of requests.** A live board looks
  dead. Re-check misses in a smaller second pass.
- Public job-board (ATS) endpoint shapes that work without auth:
  Greenhouse `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` (same domain for EU
  boards), Ashby `https://api.ashbyhq.com/posting-api/job-board/<slug>`, Lever
  `https://api.lever.co/v0/postings/<slug>?mode=json`. Greenhouse and Ashby return
  `{jobs: [...]}`, Lever a bare array, SmartRecruiters `{content: [...]}`.
- Companies on custom career portals have no such endpoint; don't pretend a scan covers them.
- Web-fetch tools truncate large boards; to count roles, query the API directly.
- Aggregator feeds tend to return stale and closed listings. Prefer the source boards.
- On every HTTP module in a loop: `Ignore` on error, a browser-like User-Agent, a timeout.
  One unreachable source must not abort the whole run.

## 10. Chaining scenarios through a webhook

On-demand scenarios can declare inputs and outputs (`interface`) and start with
`scenario-service:StartSubscenario`; look there first for a new build. The webhook pattern, which
also works from outside Make:

1. Create the called scenario with `gateway:CustomWebHook` as the first module and an empty
   config. The webhook is created with it and the URL is returned.
2. Scheduling is `{"type": "immediately"}`, and the scenario must be **active**.
3. In the caller, `http:ActionSendData` to that URL.

- **Pass parameters as `qs`, not a JSON body built as a string.** Titles contain quotes,
  commas, dashes and slashes, and string-built JSON breaks. Make encodes `qs` itself.
- The calling module needs `onerror: [{"module": "builtin:Ignore"}]`, or a failure in the
  receiver takes down the main scenario.
- If the receiver is deactivated, incoming calls queue on the hook. Look at them with
  `scenario_trigger_inspect` before you switch it back on, or old calls run all at once.
- Webhook URLs are secrets: anyone with the URL can trigger the scenario. Keep them out of
  repos and skill files.

## 11. LLM modules inside a scenario

- The Anthropic module's answer is in **`content[1].text`**, not `.result`. A wrong path gives
  an empty value, which passes a "does not contain" filter and looks like success.
- `max_tokens` and `temperature` must be **numbers**; strings give a 400.
- Ask for a strict output format with a sentinel for "nothing" (e.g. exactly `NOTHING`) and a
  separator between machine and human parts (e.g. `===MSG===`).
- **Router with two branches:** (1) output matches the expected format → write rows and
  notify, under one filter; (2) output is not `NOTHING` but doesn't match the format → send the
  raw first ~3000 characters to a person. Without branch 2, a format failure looks like "nothing
  today".
- **Writing and notifying sit in the same branch under the same filter.** Split them and the
  person gets told about items that never reached the sheet, and the same items come back the
  next day.

## 12. Google Docs templating and PDF

Copy a template → substitute blocks → export PDF → deliver.

- **Placeholders must not use curly braces.** `{{HEADLINE}}` collides with Make's own syntax
  and never gets replaced. Use `@@HEADLINE@@`.
- `google-docs:createADocumentFromTemplate` rejects an empty `requests` array ("Either values
  or image URLs are missing!"). It needs at least one `{"oldText": "@@TAG@@", "newText": "..."}`.
- More reliable: add a separate `google-docs:replaceATextInADocument` right after the copy
  (`document: {{<copy module>.id}}`, `replaceText: [{oldText, newText}, ...]`), so tags are
  replaced even if `requests` ran empty.
- `google-docs:exportADocument` with `mimeType: "application/pdf"` returns the PDF in `data`.
- Verify by reading the produced document back: leftover `@@TAG@@` means substitution failed.

### Getting a file from a chat agent to a messenger

A chat agent can't hand Make a binary: blueprints are JSON, and inlining base64 costs tens of
thousands of tokens per PDF. Let Drive do the conversion instead:

1. From the chat, Drive `create_file` with `contentMimeType: "text/html"`; it converts into a
   Google Doc. Keep the markup simple (`h1/h2`, `p`, `b`, `i`, `table border="1"`, `hr`).
2. In the scenario, `google-drive:ActionGetFile` v3 with `parameters.account` and
   `formatDocuments: "application/pdf"`. The other `format*` fields are also required; any
   valid value works.
3. `telegram:SendDocument` with `sendType: "send_bydata"`, `data: "{{1.data}}"`, `filename`,
   `contentType: "application/pdf"`.

Text goes in a separate `SendReplyMessage` before the document; with `parseMode: "HTML"` only
`<b>` and `<i>` are safe. `replyMarkup: ""` and `replyMarkupAssembleType` are rejected as
unknown fields; remove them. If a Telegram module succeeds and no message arrives, check the
bot and chat in the module's output (`chat.username`) in run history.

Messages from Telegram are invisible to a chat agent. If an agent-run review must see a
scenario's findings, also send them by email to a mailbox the agent reads.

### Drive files from a chat agent into a scenario

- Raw `.json` uploads break `google-drive:TriggerNewFile` (it downloads via a retired v2
  `downloadUrl` and fails with `Invalid URI`). Upload as `text/plain` **with conversion on** so
  the file becomes a Google Doc, and set `formatDocuments: "text/plain"` on the trigger.
- The Doc export carries a BOM, so `ParseJSON` on it fails. Strip it:
  `{{substring(toString(1.data); indexOf(toString(1.data); "{"); length(toString(1.data)))}}`.
- `lastIndexOf` doesn't exist in Make. `indexOf`, `substring`, `length`, `replace` do.
- `ParseJSON` needs a data structure, or the scenario saves as invalid and downstream mappings
  don't resolve.
- `google-drive:ActionTrashFile` takes `id`, not `fileId`. With the wrong key the run succeeds,
  the file is never trashed, and every poll re-processes it.
- The Drive app has no Move module: use `ActionUpdateFile` with `folderId` (rename via `title`
  in the same call).

## 13. Gmail from Make

- **Check the module version first** (`app_find` returns it; you want version 4). The old Gmail app's
  draft module needs a restricted-scope connection, and Make doesn't grant restricted scopes to
  consumer `@gmail.com` accounts. Hours can go into OAuth and IMAP workarounds when only the
  version was wrong.
- `createADraft` v4 fields: `to` (array of bare addresses), `subject`, `content`,
  `bodyType: "rawHtml"`, `cc` / `bcc` (arrays), `threadId` (the draft becomes a reply in that
  thread). It carries attachments.
- **No HTML entities in `content`.** With `rawHtml`, `&uuml;` renders in the HTML part only;
  Gmail builds the text/plain part by stripping tags and doesn't decode entities. Write real
  UTF-8 characters.
- Strip the reply prefix from an incoming subject, or "AW: ..." becomes "Re: AW: ...".
- `sendADraftEmail` needs a `draftId`, which a search module doesn't return (it returns
  `messageId`). To "send a draft", use `sendAnEmail` with the same body, then `deleteAnEmail`
  on the draft's `messageId`, in that order, so a failed send keeps the draft.
- Several draft modules in one flow run sequentially; no router needed.
- **One draft scenario per mailbox, no router.** Writing into the wrong mailbox is the most
  expensive mistake here, and separate scenarios make it structurally impossible.
- Drafts don't come back from a normal search; search `in:draft` explicitly.

### Reading a mailbox into a scratch sheet

When the agent can't read a mailbox directly: `makeAPICall` `values:batchClear` → Gmail search
(`q`, `limit`, `format: full`) → `addRow` (`RAW`, no headers) with date, sender, subject, first N
characters, `threadId`, labels, message id. The agent then reads the sheet.

- **One operation per email.** Size `q` and `limit` to the need, but don't truncate: a too-small
  limit once cut off 38 hits and the one that mattered was among them.
- **The clear range must start on the row `addRow` writes to.** Without a header, `addRow`
  writes the first email into row 1. Clearing from `A2` leaves row 1 alive forever, and it reads
  as an extra email in the next export.
- The reader isn't re-entrant: one scratch sheet, cleared at start. Two concurrent runs corrupt
  each other; add a lock.
- The scratch sheet must live in the Drive the agent reads, or Make writes and the agent sees
  nothing.
- **An empty reader result means nothing until you've confirmed the sheet still exists.** A
  deleted sheet still gives `SUCCESS`: `makeAPICall` ignores 404 and `addRow` with no bundles
  doesn't run.

## 14. Why SUCCESS means nothing

- `scenario_execution_get` gives the outcome, not what each module did. Use
  `scenario_execution_inspect` for the list of modules that ran and
  `scenario_execution_module_get` for one module's real input and output.
- `makeAPICall` doesn't treat 404 as an error.
- A module that receives no bundles doesn't run and doesn't complain.
- A transport 502 on `scenario_run` doesn't mean the run didn't happen.

The only reliable rule: **verify by reading the target** (the sheet via CSV export, the
document, the mailbox via a reader). Operation count is a good indirect check: N modules = N
operations on a clean linear run; noticeably fewer means part of the flow didn't execute.

## 15. Checklist before walking away

- [ ] Module spec read with `module_spec`; field names compared literally?
- [ ] Connection under the name the app expects (`account` for google-drive)?
- [ ] Current state read with `scenario_get` before editing, not rebuilt from memory?
- [ ] Scenario still active after `scenario_patch` (if scheduled), or deactivated after a one-off run?
- [ ] A clock schedule (`daily`, `weekly`), not an interval, if it should run at a fixed time?
- [ ] Operations formula written down and checked against `scenario_execution_list`?
- [ ] Remaining operations checked before adding sources?
- [ ] Sheet writes in place, no full-range clear?
- [ ] No value starting with `+ = - @` under `USER_ENTERED`?
- [ ] Shared filters identical in every scenario that uses them?
- [ ] Result verified by reading the target, not by run status?
