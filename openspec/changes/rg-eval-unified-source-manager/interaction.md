# Add Source interaction contract

## First visit to the standalone tab

The Sources action, composer plus and Ctrl/⌘+K palette command open the same dialog. Close the palette first and restore a connected opener on exit. The bracketed words below represent local icons. No product icon font or remote assets are required.

~~~text
┌ Add Source ────────────────────────────────────────────────── × ┐
│ Choose one type. Switching clears your draft.                  │
│ Imports stay in this tab. Reloading clears them.                │
│                                                                │
│ ○ [pages] Files            One or more text files     Available │
│ ○ [folder] Folder          A named set of files       Available │
│ ○ [branch] Git Repository  Reviewed checkout          Paired    │
│ ○ [cylinder] Database      Approved profile           Unavailable│
│ ○ [globe] Website          Page or site               Unavailable│
│ ○ [text] Paste Text        Type or paste a note       Available │
│                                                                │
│ Choose a source type to continue.                               │
│                           [Cancel]   [+ Add to context] disabled│
└────────────────────────────────────────────────────────────────┘
~~~

Show a short reason and useful next step next to each locked option, readable even when its radio is disabled. For Git say “Open a paired workspace to review approved repositories.” For Database say “Live connections aren’t enabled.” For Website say “No web import yet. Paste text you may use.” Suppress irrelevant advice in modes without paste. No fake link, connection button or URL preview.

## After selecting Files

~~~text
 Add Source                                             ×
 ● Files   Selected · Each file becomes a separate source
   [Choose files]     Markdown or plain text
   2 ready · 3,072 bytes selected · 15 document slots left
   ▸ Guide.md    Markdown    1,024 bytes    [Remove]
   ▸ Notes.txt   Text        2,048 bytes    [Remove]
   84 of 1,000 passages · 4,360 of 100,000 UTF-16 units
   No changes until you add these two sources.
 ○ Folder  …
 ○ Git Repository  …       Paired
 ○ Database  …             Unavailable
 ○ Website  …              Unavailable
 ○ Paste Text  …
                              [Cancel] [+ Add to context]
~~~

Before switching, keep “Switching clears your draft” visible and associated with the group, including for arrow navigation. Announce cleared selections. Label a second picker action **Replace pending files** and warn that choosing again discards edits. A nonempty replacement invalidates the old review immediately. Give each edit and removal button a unique accessible name including row position even for duplicates.

Numbers are illustrative post-add totals with three starter documents. A row disclosure shows the original safe filename, editable source label, inspected text, masking or edit notice and a labeled removal action. Expand a single file by default. Display reviewed text in a faithful read-only preview alongside an explicit edit affordance if editing could normalize whitespace. Explain that edited or masked text is the source of the citation. Show original sizes separately from reviewed storage. Announce collisions beside each field, e.g. “Two sources are named Guide.md. Rename one or remove it.” Never truncate to resolve conflicts. For blocked names show only a neutral ordinal and safe reason. Removing a pending row never removes a saved source.

## Narrow layout with Folder selected

~~~text
 Add Source                         ×
 ○ Files              Available
 ● Folder             Selected
   Collection name [Field notes   ]
   ☑ I checked this folder. It has
     no links, repositories or files
     excluded by rules in parent
     folders.
   [Choose folder]
   2 eligible · 1 excluded (type)
   2,560 eligible bytes of 3,000
   ▾ north
     README.md             1,024 B
   ▾ south
     README.md             1,536 B
   15 slots left · 916 passages left
   95,640 UTF-16 units left
   This tab only. Reselect to refresh.
 ○ Git Repository     Paired
 ○ Database           Unavailable
 ○ Website            Unavailable
 ○ Paste Text         Available
   Add one collection with 2 files
 [Cancel]            [+ Add to context]
~~~

Keep the existing full curated export warning and acknowledgment before reading. Show who can use it, eligible sizes, all exclusions by reason, ordered hierarchy and proposed total. Preserve the revision disclosure. Use native disclosure controls for directories. Retain the existing one-time permission explanation. Denied or unsupported picker gives a reason and the Files or Paste alternative. Cancelling the OS picker leaves the previous review intact if still current. Never substitute flattened files.

Paste Text expands **Source name**, **Text** (multiline), a safe preview, non-space character count, actual storage and projected passages. A blank label or whitespace-only draft stays editable with a clear reason. Enter inside the editor inserts a newline.

## Availability and configuration by mode

| Choice | Standalone | Paired search or authorized roots | Exclusive PostgreSQL fixture |
|---|---|---|---|
| Files | Multi-select .md and .txt | No browser import | Locked |
| Folder | One named browser snapshot when supported | No browser import. Review granted directories separately | Locked |
| Git Repository | Paired guidance | Pinned search or separate joint root review only | Locked |
| Database | Live unavailable | Live unavailable | Locked in Add. Separate simulated workflow |
| Website | No connector | No connector | No connector |
| Paste Text | Named note | No browser import | Locked |

In the paired workspace use the same choice order, icons, availability explanation and keyboard behavior when presenting the chooser. In a read-only session label the entry **Source options** and explain that additions are unavailable before opening it. Keep existing search and authorized review directly reachable. Unknown, expired or unpaired states reveal no inventory or profile details. No enabled radio for an operation lacking exact support. Provide a plain route back to the existing operation, never an automatic preview.

### Conditional configuration

- **Git Repository**. In authorized review show only supplied display name, approved repository, selected paths, eligible preview, revision, indexing coverage and freshness. Explain a historical commit, current checked-out revision and uncommitted files separately. Unknown stays unknown. No guess from timestamps. Reuse existing registration outside Add. Branch/tag pickers would need verified resolution to an immutable commit. Name, profile, include/exclude changes and per-root preview need separate approval. No clone, paths typed into a web form or credentials.
- **Database**. In this slice keep the current isolated fixture controls outside Add. Explain “Synthetic records. No database connected.” In a future approved inline version, expand only with the appropriate current actions. Show source name, database type (PostgreSQL), trusted read-only profile label, database if disclosed, permitted schema, view and selectable columns. Hide inaccessible details. No raw connection string, arbitrary table or SQL. The proposed future inline sequence is **Test Connection** (clearly marked simulation), **Browse views**, select fields, **Preview** if permitted, review sample limits and scope, then **+ Add to context**. Testing alone never enables publication. No inferred count permission. Changed fields invalidate dependent proofs. Require independently verified server-side abandonment of completed reviews and single-use approval before moving it inline. Keep the existing fixture approval label and action until then. Never call a real database.
- **Website**. Future design only. Name, HTTPS URL, single page by default, optional same-origin crawl with maximum depth, page count and included/excluded paths, safe preview with canonical URL and fetch time, explicit refresh and URL citations. Require separately approved server-side destination policy, verified DNS and actual peer on every hop, rejection of userinfo, private, loopback, reserved, link-local and metadata addresses including IPv6 and aliases, DNS rebinding defenses, redirect rejection or full revalidation, no ambient credentials, bounded transfer and expanded sizes, redirects, concurrency, deadlines, cancellation and cleanup. Respect robots and access policy. Treat content as inert. No script execution, browser requests, prefetch or automatic sync.
- **Formats and drop**. Native picker first. Defer drag and drop until it can use identical bounds and keyboard alternatives while rejecting URLs, HTML, directories and mixed payloads. PDF and DOCX need bounded extraction, active-content controls and page or section citations. CSV and JSON need explicit encoding, row or pointer citations, structural limits and formula safety. Review each parser, privacy behavior and dependency separately.

## Keyboard, focus and feedback

Use the existing dialog pattern with a visible title, native labeled close button “Close Add Source”, a fieldset and legend, native radios and separately labeled configuration regions. Hide decorative icons. A visible checked mark and text supplement theme colors. Start focus on the title so opening cannot select an option. Tab moves to X then the group (skip disabled radios when all are locked and keep reasons readable), arrows and Space choose an available row, then Tab reaches its controls. Keep focus on the radio on expansion. No interactive descendants inside a label. Hidden panes leave the tab order and accessibility tree. Return focus after row deletion to the next row or picker. Tab and Shift+Tab stay inside. Preserve native Escape behavior in the file picker first.

Place live feedback inside the active dialog. Use the workspace notice only after closing. Intercept native dialog cancellation during work. Update the guide to explain 20 document slots including disabled documents and one slot per eligible folder child. Distinguish included from searchable under Only and Studio limits.

Use one scrollable body and reachable footer with a visible reason associated with the primary button, even when disabled. At narrow widths stack metadata and actions, allow wrapping anywhere in names and errors, keep focus visible above the footer, preserve zoom and touch targets. Respect existing fonts, spacing and light/dark tokens. Target at least 4.5:1 normal text and 3:1 focus and control contrast. Test at 200% zoom and 320 CSS pixels. Announce meaningful state changes via a polite status region and errors once with field associations. Use determinate progress only for known totals.

**+ Add to context** is the only publish action, including keyboard activation on that button. No implicit form submission. While working show e.g. “Indexing Field notes · 1 of 2 files · 1 remaining”. Disable duplicate confirmation and changing type. X, Cancel and Escape request the same safe stop before commit. While cleanup is unresolved show “Stopping…”. At commit report success once, close, focus the first new source (or its reachable Sources control on mobile) and announce the total added and any narrower search. On dismissal restore the invoker or a connected Sources fallback. On failure focus the summary, explain the correction and leave safe edits available when possible. Retry needs fresh review and confirmation.

## Operator walkthrough

1. In the local browser open Add Source, try Paste Text, then switch to Files. Check the old text is gone. Choose two synthetic notes and remove one. Cancel. Existing search and source count stay unchanged.
2. Reopen, choose both notes, confirm once and find two independently included rows. Exclude one, search for its unique marker and observe no supporting evidence. Include it again.
3. Add the curated two-README folder shown above. Search only Field notes and inspect the exact relative path and byte range. Add a pasted note and verify that the Only indicator persists. Choose **All selected sources** to search it.
4. Refresh the folder from Sources. Read the warning before picking a replacement. Cancel after receipt and verify old citations stay unavailable. Reselect, review the diff and explicitly approve the new snapshot. Remove it from context and compare that reversible action with discarding the tab copy.
5. In a separately authorized paired test verify source options describe the actual grant, with no local notes visible. Review all approved roots through the original control. No manual JSON, shell or configuration editing is needed for supported in-app actions.
