# The Five Levels in Practice

Examples use FastAPI with Jinja2 templates. Any server template engine works
the same way: Django, Rails, Laravel, Go templates, Razor, ETA, Astro.

## Level 1: static HTML

Server-generated HTML with links and forms. No client JavaScript of the
project's own.

- Every interaction is a navigation or a form submit, and the server returns
  a full page.
- Reuse markup through template partials or macros, one per component.
- Put view state in the URL (`/orders?page=2&sort=date`) so it's bookmarkable.

This is also the floor every higher level falls back to: if the JS fails to
load, the page still works at level 1.

## Level 2: HTML plus htmx

htmx attributes on ordinary links and forms fetch an HTML fragment and swap
it into the page. The server still renders all markup.

```html
<form action="/cart/items/42" method="post"
      hx-post="/cart/items/42" hx-target="#cart-line-42" hx-swap="outerHTML">
  <label for="qty-42">Quantity</label>
  <input id="qty-42" name="quantity" type="number" value="1">
  <button type="submit">Update</button>
</form>
```

```python
@app.post("/cart/items/{item_id}", response_class=HTMLResponse)
async def update_item(request: Request, item_id: int, quantity: Annotated[int, Form()]):
    line = cart.update(request.session, item_id, quantity)
    template = "partials/cart_line.html" if request.headers.get("HX-Request") else "cart.html"
    return templates.TemplateResponse(request, template, {"line": line, "cart": cart})
```

- One route serves both paths: a fragment for htmx (`HX-Request` header) and
  the full page otherwise.
- Use out-of-band swaps (`hx-swap-oob`) for a second region that changes with
  the first, such as a subtotal.
- Return validation errors as a re-rendered form fragment, the same markup a
  full-page submit would show.
- `hx-push-url` keeps the URL in step when a swap changes what the page is
  showing.

Common mistake: returning JSON and building markup in JS. That's a level-3
or level-5 pattern wearing htmx.

## Level 3: htmx plus vanilla JS

Small, self-contained ES modules for client polish htmx can't do alone:
instant validation as someone types, a character counter, copy-to-clipboard,
a confirmation before a destructive action, optimistic UI.

- One module per behavior, attached to markup by a data attribute or class.
- Bind behavior inside `htmx.onLoad(el => ...)` so it also runs on swapped-in
  content, and scope queries to `el`.
- No client-side copy of server data. The module reads the DOM it's attached
  to and talks to the server through htmx or a form.
- No build step is required; native modules load directly. Add a bundler
  only when the module count makes it worth it.

Common mistake: reaching for Alpine or a framework for something that's ten
lines of `addEventListener`.

## Level 4: htmx plus web components

Custom elements for complex, stateful, reusable widgets: a sortable and
keyboard-operable schedule grid, a rich date-range picker, a chart with
interactive filtering. Lit fits here because it doesn't impose routing,
global state, or an app architecture.

- The server still renders the page, and the element receives its data
  through attributes or child markup.
- Each element owns its own state. When it needs to tell the page something,
  it dispatches a DOM event; htmx can listen with `hx-trigger`.
- A design system's global CSS doesn't reach inside shadow DOM. If the
  element should use site styles, render into light DOM (in Lit, override
  `createRenderRoot()` to return `this`).

Common mistake: several elements passing state between each other through
events, shared globals, or a hand-built store. Once coordination is the main
problem, that's the signal for level 5.

## Level 5: full framework

A framework with one component model, shared client state, and client-side
routing, chosen when a cohesive client app model is indispensable.

- Prefer server rendering in the framework (Next.js, SolidStart, Remix-style
  routes) so the first paint is usable before JS runs.
- Keep server data in the server's hands: fetch it through the framework's
  loaders or a query cache, not a hand-maintained global store.
- Islands (Astro, or framework components mounted into server pages) put
  level-5 components only where needed and leave the rest of the site lower.

Common mistake: choosing level 5 for the whole product because one screen
needs it. Mount that screen as an island or a separate route.
