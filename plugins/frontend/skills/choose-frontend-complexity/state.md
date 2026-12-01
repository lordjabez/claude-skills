# Where State Lives

Below level 5, the server is the authority for application state. The client
shows state; it doesn't own it.

| State | Where it lives | Example |
| --- | --- | --- |
| Domain data and derived values | Server, rendered into HTML | Cart totals calculated and validated on the server |
| View state someone might share or reload | URL query parameters | `/?page=2&sort=price` |
| Cross-cutting values for one visitor | Server session | Theme, signed-in user, preferences |
| Transient UI state | The DOM itself | Which accordion is open, a draft in a text field |
| Widget-internal state (level 4) | The custom element | Current drag position in a grid |

Rules that follow from the table:

- After a change, the server re-renders the affected markup and sends it
  back. Update a second region in the same response with an out-of-band swap
  instead of syncing it on the client.
- Optimistic updates (showing the result before the server answers) are
  fine, but the server's response replaces them and has the final say.
- Validation runs on the server every time. Client-side validation at level 3
  is a convenience layered on top, never the only check.
- No client stores, contexts, or effect-based syncing for data the server
  already holds. Needing them for real is one of the signals for level 5.
