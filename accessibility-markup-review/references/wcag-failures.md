# WCAG Failures This Review Covers

The scanner reports structural problems. These notes say which WCAG 2.2 success criterion is involved and what the fix usually is. Line numbers come from `scan_markup.py`.

## A11Y-001 — document language

**Criterion:** 3.1.1 Language of Page (A).

A full document needs `lang` on `html`, for example `lang="en"`. Fragments that are rendered inside an existing document may omit `html`. If the scanner reports this on a partial, say so and do not add a second `html` element.

## A11Y-002 — image name

**Criterion:** 1.1.1 Non-text Content (A).

- Informative image: `alt` states the information, not the file name.
- Decorative image: `alt=""` and no `title`.
- Missing `alt` is a failure. Empty `alt` is a choice, and it is the wrong choice when the image is the only thing conveying the status.

Do not generate alt text by splitting the filename.

## A11Y-003 — control label

**Criterion:** 1.3.1 Info and Relationships (A), 4.1.2 Name, Role, Value (A), 3.3.2 Labels or Instructions (A).

Prefer a visible `<label for="id">` whose `for` matches the control `id`. Use `aria-label` only when a visible label would be redundant, such as a search box that already shows a magnifying-glass icon and a placeholder is not a substitute for the name.

Placeholder text disappears while typing. It is not a label.

## A11Y-004 — empty button or link

**Criterion:** 2.4.4 Link Purpose (A), 4.1.2 Name, Role, Value (A).

Icon-only buttons need `aria-label` that says the action (`Close`, `Delete invoice inv_1001`). An `aria-label` of `button` or `icon` fails the same criterion in spirit; rename it.

A link whose only content is an image must get its name from that image's `alt` or from `aria-label`.

## A11Y-005 — click handler on a non-control

**Criterion:** 2.1.1 Keyboard (A).

A `div` or `span` with `onclick` is not in tab order and has no role. Use `button` for an action and `a href` for navigation. Do not add `tabindex="0"` and a click handler as the first fix.

## After the scanner is clean

Check these by looking at the CSS and the running page:

- Focus is visible (2.4.7, and 2.4.11 Focus Not Obscured at AA in 2.2).
- Text contrast is at least 4.5:1, large text at least 3:1 (1.4.3).
- The tab order matches the visual order (2.4.3).
- Status messages that appear without a focus change use a live region when the user needs to hear them (4.1.3).
