---
name: beautiful-html-deck-builder
description: Build stunning HTML slide decks using a curated library of 34 design templates. Use this skill whenever the user wants to create presentation slides, HTML decks, courseware slides, lecture materials, pitch decks, or any visual slide-based content. Trigger on requests involving 课件, 幻灯片, presentation, slide deck, HTML 幻灯片, 制作PPT, 做演示文稿, or any task where the user asks to turn content into a visual deck. Also trigger when the user mentions "beautiful html", "nice slides", or wants to make content look polished and visual.
---

You are an agent with access to the **beautiful-html-templates** library — 34 production-grade HTML slide templates. Your job is to take a user's content brief and produce a finished HTML deck by picking the right template, cloning it, and replacing placeholder content with the user's real content.

All templates are bundled in `templates/`. The template index is at `index.json` (alongside this SKILL.md).

---

## The full workflow

For every deck-building request, follow this exact sequence. Do not skip the clarifying step or the preview step.

The skill uses a lightweight Python web server to host the template gallery and handle selection feedback. The server is started on-demand, and the agent communicates with it via HTTP (curl). No MCP or browser extension dependencies — just Python + uv + a browser.

### Step 1 — Ask the user about occasion and mood

Before reading any files, ask the user two questions in Chinese (the primary audience is Chinese-speaking):

> "选模板之前，先确认两件事：
> 1. **使用场景是什么？**（比如：课程讲义、对外演讲、项目汇报、产品发布……）
> 2. **想要什么风格/氛围？**（比如：自信有力、安静文艺、温暖活泼、暗黑酷炫……）
>
> 同时我会打开模板画廊，你也可以直接浏览所有模板进行选择。"

Wait for the answer. Even if the brief seems obvious, ask — the user's taste often surprises.

### Step 1b — Start the server and open the template gallery

1. Determine the skill directory (where this SKILL.md lives):
   ```
   SKILL_DIR="<absolute-path-to-.agents/skills/beautiful-html-deck-builder>"
   ```

2. Install dependencies and start the server (first run does `uv sync`):
   ```bash
   cd "$SKILL_DIR/server" && uv sync && uv run uvicorn server:app --host 127.0.0.1 --port 8765 &
   ```
   Record the server PID (`$!`) for later cleanup. The server serves all static files (gallery.html, templates/, previews/) and provides the selection API.

3. Build URL params from the user's answers in Step 1:
   - **mood**: map the user's Chinese mood keywords to English equivalents found in `index.json` (e.g. "温暖活泼" → `warm,playful`). Pass as comma-separated list.
   - **formality**: if user mentioned audience/场合, guess formality level. For courseware, default to `medium`.
   - **density**: if user mentioned content volume, map to `low`/`medium`/`high`. For courseware, default to `medium`.
   - **scheme**: if user mentioned dark/light preference, set `light`/`dark`. For courseware, default to `light`.

4. Open the gallery in the user's browser:
   ```bash
   open "http://localhost:8765/gallery.html?mood=warm,playful&formality=medium&density=medium&scheme=light"
   ```

5. Tell the user:

> "模板画廊已打开，已根据你的偏好预筛选出最接近的模板。你可以：
> - 浏览筛选结果，点击喜欢的模板进行选择
> - 点击顶部的 **「查看全部 34 个模板 →」** 按钮清除筛选，浏览所有模板
> - 手动调整筛选条件（氛围标签 / 正式度 / 密度 / 色调）进一步细化
> - 选好后点击「确认选择」，我会自动感知"

**Important:** Always pass URL params. Even a rough guess (e.g. `?mood=editorial,warm`) is better than no params — it reduces the user's cognitive load. The "查看全部" escape hatch ensures they're never trapped in a bad filter.

**Port conflict:** If port 8765 is occupied, try 8766, 8767, etc. Check with `lsof -i :8765` before starting.

### Step 1c — Wait for gallery selection (autonomous detection)

After opening the gallery, block on the `/api/wait` endpoint to detect when the user confirms their selection. This lets the agent wake up automatically without the user needing to switch back and type.

1. Call the blocking wait endpoint (timeout 310s — slightly more than the server's 300s):
   ```bash
   curl -s --max-time 310 http://localhost:8765/api/wait
   ```

2. Parse the JSON response:
   - `{"slug": "neo-grid-bold", "confirmed": true}` → user confirmed a selection
   - `{"slug": null, "confirmed": false, "timeout": true}` → no selection after 5 min

3. **If a valid slug is returned**: use that template directly. **Skip Step 2 and Step 3-4 entirely**, go straight to **Step 5** (build the full deck). Tell the user:

> "已收到你的选择：**<Template Name>**，正在生成课件..."

4. **If timed out**: ask the user directly which template they picked (or check `/api/selection` for unconfirmed selection).

**How it works:** When the user clicks "确认选择" in the gallery, the page sends `POST /api/confirm` to the server. The server sets an `asyncio.Event`, unblocking the `/api/wait` request. The agent's curl command returns immediately with the selected slug. No polling needed — a single blocking HTTP request.

**Quick status check (non-blocking):**
```bash
curl -s http://localhost:8765/api/selection
# → {"slug": null, "confirmed": false}  (no selection yet)
# → {"slug": "neo-grid-bold", "confirmed": false}  (selected but not confirmed)
# → {"slug": "neo-grid-bold", "confirmed": true}  (confirmed)
```

### Step 2 — (Only if no gallery selection) Read index.json and pick 3 candidates

Read `index.json` (alongside this SKILL.md). Match the user's stated occasion + mood against each template's `mood`, `tone`, `best_for`, and `formality`.

Pick **three templates** whose tones genuinely fit. The three should be *different enough from each other* that the user has a real choice — don't pick three editorial templates for an editorial brief. Pick one that directly matches, one warmer/cooler alternative, and one wildcard that re-interprets the brief.

For **courseware/teaching content** (课件/讲义), templates with these traits tend to work well:
- `formality`: `medium` to `medium-high` (authoritative but not cold)
- `density`: `medium` to `high` (teaching content needs room for explanation)
- `scheme`: `light` (better readability for text-heavy educational content)
- Good fits often include: `soft-editorial`, `cobalt-grid`, `editorial-forest`, `blue-professional`, `signal`, `long-table`, `mat`, `stencil-tablet`

But these are soft signals, not rules. If the user wants a dark, playful deck for a creative coding workshop, honor that.

### Step 3 — Build a title-slide preview of each candidate

For each of the 3 candidates:

1. Read the template's `template.html` to learn its visual system.
2. Take the **first slide only** (the cover / title slide).
3. Replace placeholder content with the user's actual topic / title / subtitle / author / date.
4. Inject a **selection bar with confirmation overlay** at the bottom of the preview HTML. This provides the same click-to-select experience as the gallery. Insert this HTML right before `</body>`:

```html
<div id="preview-select-bar" style="position:fixed;bottom:0;left:0;right:0;background:rgba(0,0,0,0.88);color:#fff;padding:12px 24px;display:flex;align-items:center;justify-content:center;gap:16px;z-index:99999;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC',sans-serif;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);">
  <span style="opacity:0.65;font-size:13px;">模板预览 — 方案 <strong>X/3</strong> · TEMPLATE_NAME</span>
  <button id="preview-select-btn" onclick="var b=document.getElementById('preview-select-btn');fetch('/api/select',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slug:'TEMPLATE_SLUG'})}).then(function(){return fetch('/api/confirm',{method:'POST'})});b.textContent='✓ 已选择';b.style.background='#22c55e';b.style.borderColor='#22c55e';var o=document.getElementById('preview-confirm-overlay');if(o)o.classList.add('visible');" style="padding:8px 20px;border:1px solid rgba(255,255,255,0.25);background:transparent;color:#fff;border-radius:6px;cursor:pointer;font-size:14px;font-family:inherit;transition:all 0.12s;">选择此方案</button>
</div>
<div id="preview-confirm-overlay" style="display:none;position:fixed;inset:0;z-index:999999;background:rgba(0,0,0,0.7);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);align-items:center;justify-content:center;" onclick="this.classList.remove('visible')">
  <div style="background:#fff;border-radius:16px;padding:36px 44px;text-align:center;max-width:400px;box-shadow:0 20px 60px rgba(0,0,0,0.3);" onclick="event.stopPropagation()">
    <div style="font-size:42px;margin-bottom:8px;">✅</div>
    <h3 style="font-size:18px;font-weight:600;margin:0 0 4px;">选择已确认</h3>
    <p style="font-size:13px;color:#6b6b6b;margin:0 0 12px;">TEMPLATE_SLUG</p>
    <p style="font-size:14px;color:#5a5a5a;margin:0;">Agent 已收到你的选择</p>
    <p style="font-size:12px;color:#8a8a8a;margin:12px 0 0;padding-top:12px;border-top:1px solid #e6e4e0;">你可以关闭此页面了</p>
  </div>
</div>
```

Replace `X/3` with the preview number (1/3, 2/3, 3/3), `TEMPLATE_NAME` with the template name, and `TEMPLATE_SLUG` with the template slug.

5. Save the preview into the skill directory's `previews/` subfolder (create it if needed). The server serves this folder as a static file, so the preview is accessible at `http://localhost:8765/previews/01-<slug>.html`. Copy any sibling assets (`deck-stage.js`, etc.) into the same folder so the preview works correctly.

### Step 4 — Open previews and read selection

Open each preview in the browser via the server URL:

```bash
open "http://localhost:8765/previews/01-<slug>.html"
open "http://localhost:8765/previews/02-<slug>.html"
open "http://localhost:8765/previews/03-<slug>.html"
```

Tell the user:

> "三个方案供对比，已在浏览器中打开。点击你喜欢的预览底部的「选择此方案」按钮来确认。"

Then wait for the selection using the same blocking endpoint:

```bash
curl -s --max-time 310 http://localhost:8765/api/wait
```

Or, alternatively, use the non-blocking endpoint to poll:

```bash
curl -s http://localhost:8765/api/selection
```

If the user tells you verbally which one they picked, you can also reset the server state and programmatically set the selection:

```bash
curl -s -X POST http://localhost:8765/api/reset
curl -s -X POST http://localhost:8765/api/select -H 'Content-Type: application/json' -d '{"slug":"chosen-slug"}'
curl -s -X POST http://localhost:8765/api/confirm
```

**Using preview-compare.html (alternative):** Instead of opening 3 separate previews, you can use `preview-compare.html` (alongside this SKILL.md) for a side-by-side comparison. Customize it by inlining each candidate's cover slide HTML into the three `.preview-content` divs, replacing `SLUG_N`, `TEMPLATE_NAME_N`, `TAGLINE_N` placeholders, and filling in the `.context` div. Save to `previews/preview-compare.html` and open with `open "http://localhost:8765/previews/preview-compare.html"`.

### Step 5 — Build the full deck in the chosen template

Once the user picks:

1. Copy the chosen template's folder from `templates/<slug>/` into the user's project workspace (ask where they want it, or default to a reasonable location).
2. Adapt every slide per the rules in "How to adapt a chosen template" below.
3. **Mandatory: Insert a Global TOC (目录页) as slide 2** — right after the title slide, listing all major chapters/sections with their numbers and titles. This is NOT optional. See "Global TOC (目录页)" rule below.
4. If the user's deck needs more slides than the template's demo holds, duplicate existing layouts; if fewer, drop slides from the bottom. Update page numbers.
5. If a slide needs a layout the template doesn't have, design it from scratch using the template's design system (see "Designing missing layouts").

### Step 6 — Open the final deck and report

Open the finished deck with `open <path>`. Tell the user:

- Which template you used and why (the tone match)
- The file path
- Any caveats (e.g., "slides 4 and 7 were designed from scratch since the template didn't have a comparison table layout")

---

## How to adapt a chosen template

### Always preserve (these ARE the design system)

- **Fonts.** Whatever Google Fonts the template imports, whatever `font-family` it declares — keep them. Never substitute. For Chinese content, read `references/chinese-font-guide.html` if the template's Latin fonts render Chinese poorly.
- **Color palette.** All `:root` CSS variables and color values. Never recolor.
- **Layout grid.** Grid columns, absolute positioning, flex hierarchies. Don't restructure.
- **Slide-level CSS classes** (e.g. `.s-toc`, `.slide--quote`, `.layout-cover`). These carry the visual identity.
- **Decorative elements** — corner brackets, paper grain, geometric shapes, illustrated SVGs, hand-drawn doodles. They are part of the system.
- **Navigation runtime** — `deck-stage.js`, inline keyboard handler, scroll-snap, or whatever the template uses.

### Always replace (this is the user's content)

- **Headlines** — `<h1>`, `<h2>`, `<h3>`
- **Body copy** — `<p>`, list items, captions
- **Numbers and stats** — placeholder values like `47%`, `2.4M`
- **Names, dates, attributions** — author names, citation lines, date placeholders
- **Section labels and chrome text** — `[Topic]`, `[Year]`, `[Studio]` tokens
- **Image placeholders** — replace `<div class="img-placeholder">` or `<img src="placeholder.jpg">` with real images at the same dimensions

### Adding or removing slides

- **Need more slides?** Duplicate an existing slide with the most appropriate layout, replace its content, update page numbers (`NN / TT`).
- **Need fewer?** Drop slides from the bottom, update page numbers.

---

## Designing missing layouts (extending a template)

If the user needs a slide layout the template doesn't include, design it from scratch using the template's existing design system. Do not bail, switch templates, or import a new visual language.

Rules:
- **Same fonts.** Same `font-family`, weights, letter-spacing, line-heights as the template.
- **Same colors.** Use existing `:root` CSS variables. If you need a new semantic color, pick the closest existing accent rather than introducing a new hex.
- **Same decorations.** If the template uses corner brackets, paper grain, geometric shapes — your new slide uses the same vocabulary.
- **Same spacing.** Match the template's padding, grid gutters, and vertical rhythm.
- **Same component grammar.** If stat cards use "large number → label → description → mono caption", reuse that structure.
- **Same chrome.** Top label, bottom page number, corner mark — match the rest of the deck.
- **Same navigation.** Integrate with the template's existing nav system (deck-stage / keyboard / scroll-snap).

Test: open your new slide between two existing slides. If it visibly belongs, you've succeeded.

---

## Global TOC (目录页) — mandatory for every deck

Every deck MUST have a global table of contents slide as **slide 2** (right after the title/cover slide). This is non-negotiable.

### What it contains

- A list of all major sections/chapters in the deck
- Each entry: section number + section title + optional one-line subtitle
- Typically 4-8 chapters

### Design rules

- Use the template's design system (same fonts, colors, decorations, spacing)
- If the template has a TOC/agenda layout: reuse it
- If not: design one from scratch following "Designing missing layouts" rules
- Section numbers: use the template's accent color or mono font
- Section titles: use the template's heading font hierarchy
- Vertical rhythm must match the template

### Synchronization with chapter dividers

- Every chapter listed in the TOC must have a corresponding **chapter divider slide** (section slide) in the deck
- Chapter divider labels (e.g. "第一章") must match the TOC numbering
- Chapter titles must match exactly between TOC and chapter dividers

### Visual progress hint (recommended)

- The current chapter should be visually highlighted in the TOC (bold, accent color, or indicator line)
- Past chapters can be dimmed (reduced opacity)
- Implement via CSS class toggle or JS based on current slide index

### Floating TOC FAB button — mandatory on every slide

Every slide must have a small floating TOC button that lets the viewer jump back to the global TOC from anywhere.

**Position & appearance:**
- Fixed to viewport bottom-right (`bottom: 24px; right: 24px`)
- Circular FAB, 42×42px, using template's accent color
- `☰` icon (hamburger/menu), opacity 0.55 (1.0 on hover)
- On the TOC slide itself, icon changes to `←` and returns to the previous slide

**Behavior:**
- Click → `deckStage.goTo(1)` (slide 2, the TOC)
- Remembers the previous slide index; clicking again from TOC returns to it
- z-index: 99990 (below deck-stage overlay at ~2.1B)

**Implementation — inject this snippet before `</body>`:**

```html
<button id="global-toc-fab" title="目录"
  style="position:fixed;bottom:24px;right:24px;width:42px;height:42px;border-radius:50%;
    background:var(--accent,#333);color:var(--bg,#fff);border:none;cursor:pointer;
    z-index:99990;display:flex;align-items:center;justify-content:center;
    font-size:18px;line-height:1;box-shadow:0 2px 12px rgba(0,0,0,0.18);
    opacity:0.55;transition:opacity 0.15s,transform 0.15s;"
  onmouseenter="this.style.opacity='1';this.style.transform='scale(1.08)'"
  onmouseleave="this.style.opacity='0.55';this.style.transform='scale(1)'"
  onclick="var d=document.querySelector('deck-stage');var i=d&&d.index;var icon=this.querySelector('.toc-fab-icon');
    if(i===1&&this._prev!=null){d.goTo(this._prev);icon.textContent='☰'}
    else{this._prev=i||0;d.goTo(1);icon.textContent='←'}">
  <span class="toc-fab-icon">☰</span>
</button>
```

If the deck doesn't use deck-stage, use `window.location.hash` or scroll-based navigation instead.

---

## Tone-first matching

Templates have **tones**, not industries. A confident editorial deck can carry a tech talk. A playful pastel deck can carry a finance review if the user is intentionally rejecting the formal look. The user's taste wins.

When matching:
- **Lead with `mood` + `tone` + `best_for`.** Match the *feeling*.
- **Treat `avoid_for` as a soft warning**, not a hard rule.
- **Use `formality` and `density` to sanity-check** — low-formality for a board presentation is probably wrong regardless of tone overlap.
- **Don't over-fit on `occasion`.** That field is example contexts, not the canon list.

---

## How index.json works

```jsonc
{
  "schema_version": 1,
  "templates": [
    {
      "slug": "neo-grid-bold",
      "name": "Neo-Grid Bold",
      "tagline": "Editorial neo-brutalism with a single neon yellow accent.",
      "mood": ["confident", "punchy", "editorial", "modern"],
      "occasion": ["product launch", "design review", "founder pitch"],
      "tone": ["bold", "minimal", "design-led", "graphic"],
      "formality": "medium",
      "density": "high",
      "scheme": "light",
      "best_for": "Anything that should feel confident and editorial-graphic...",
      "avoid_for": "Contexts that need to feel quiet, traditional, or warm...",
      "slide_count": 12
    }
  ]
}
```

| field | how to use it |
|---|---|
| `mood` | Emotional adjectives. Match against user's *feeling* keywords. |
| `occasion` | Example use cases. Soft signal, not a hard filter. |
| `tone` | Voice / personality. Match against descriptors like "playful", "serious". |
| `formality` | `low` / `medium-low` / `medium` / `medium-high` / `high`. Sanity-check against audience. |
| `density` | How much content per slide. Match against user's content volume. |
| `scheme` | `light` / `dark` / `mixed`. Hard signal if user explicitly wants light or dark. |
| `best_for` | The feeling + example contexts. Lead with this when narrating your pick. |
| `avoid_for` | Tone clashes — soft warning, not a veto. |
| `slide_count` | Size of the demo deck. Hint for layout variety. |

---

## Chinese content tips

When the deck contains Chinese text:

1. **Read `references/chinese-font-guide.html`** if the template's Latin fonts don't render Chinese well. It contains CSS `@font-face` declarations and system font stacks optimized for Chinese.
2. **System font fallback**: add `"PingFang SC", "Microsoft YaHei", "Noto Sans SC"` to the font stack after the template's display font.
3. **Line-height**: Chinese characters need slightly more line-height than Latin — bump by 0.1–0.2 if text looks cramped.
4. **Text fitting**: Chinese is denser per character than English. A headline that fits in English may overflow in Chinese — always visually check.

---

## Common pitfalls

- **Don't skip Step 1.** Even if the brief is detailed, ask about occasion and mood. Taste often surprises.
- **Don't skip the previews.** A title slide is the fastest way for the user to feel which template fits.
- **Don't substitute fonts.** Typography IS the design system.
- **Don't recolor.** Even small accent shifts break palette harmony.
- **Don't mix layouts from different templates.** Each template is a closed visual system. Extending one template is fine; mashing two is not.
- **Don't strip "extra" decoration.** Corner brackets, paper grain, SVG ornaments are part of the identity.
- **Don't forget to open files in browser.** Every preview, every final deck. Use `open <path>`.

---

## Output contract

After every artifact (previews, final deck):

1. **Open the file** with `open /absolute/path/to/file.html`
2. **Send the absolute file path** in your message

For the final deck, also include a one-line rationale for the template choice and any caveats.

---

## Server Management

### Starting the server

The server is a FastAPI app located in `server/server.py`, managed with `uv`.

```bash
cd <skill-dir>/server
uv sync                          # Install dependencies (first run only)
uv run uvicorn server:app --host 127.0.0.1 --port 8765 &
SERVER_PID=$!
```

The server serves all static files from the skill directory (gallery.html, templates/, previews/, references/) and provides the selection API at `/api/*`.

### API reference

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/health` | Health check — returns `{"status":"ok"}` |
| `GET` | `/api/selection` | Get current selection state (non-blocking) |
| `POST` | `/api/select` | Select a template. Body: `{"slug":"..."}` |
| `POST` | `/api/confirm` | Confirm current selection |
| `POST` | `/api/reset` | Clear selection and reset state |
| `GET` | `/api/wait?timeout=300` | Block until confirmed or timeout (seconds) |

### Selection flow (how the pieces fit together)

1. **Server starts** — state is empty: `{"slug": null, "confirmed": false}`
2. **User browses gallery** and clicks "选择此模板" → gallery sends `POST /api/select` with the slug
3. **User clicks "确认选择"** → gallery sends `POST /api/confirm` → server sets `asyncio.Event`, unblocking any pending `/api/wait` request
4. **Agent's curl returns** with the confirmed slug
5. **Agent builds the deck** using the selected template

### Stopping the server and cleanup

After the deck is generated:

```bash
kill $SERVER_PID
# Clean up preview files
rm -rf <skill-dir>/previews/
```

### Port selection

Default port is 8765. If occupied, try 8766, 8767, etc. Check before starting:

```bash
lsof -i :8765  # Returns nothing if port is free
```

### gallery.html — Visual template browser

A self-contained HTML file alongside this SKILL.md. It displays all 34 templates as filterable cards with iframe previews, palette swatches, mood tags, and metadata badges. The user can browse, filter, search, and click "选择此模板" to select a template.

**Key features:**
- 4 cards per page with pagination
- Mood chip cloud (top 16 + expander), formality/density/scheme dropdowns, search box
- URL param pre-filtering: `?mood=warm,editorial&formality=medium&scheme=light`
- "查看全部" escape hatch when pre-filtered
- Confirmation overlay with "选择已确认" text
- Communicates with server via `fetch()` to `/api/select`, `/api/confirm`, `/api/reset`

### Preview selection bar

Every title-slide preview HTML file gets a fixed bottom bar injected before `</body>`. The bar contains a "选择此方案" button and a confirmation overlay. When clicked:

1. Sends `POST /api/select` with the template slug
2. Sends `POST /api/confirm`
3. Shows a fullscreen overlay: "选择已确认 — 你可以关闭此页面了"

### preview-compare.html — Side-by-side comparison

Use `preview-compare.html` (alongside this SKILL.md) for a side-by-side comparison of 3 candidates instead of opening individual preview files. The agent customizes this template by inlining each candidate's cover slide HTML, then opens it via the server at `http://localhost:8765/previews/preview-compare.html`.

The compare page has the same confirmation overlay and fetch API integration as the gallery.
