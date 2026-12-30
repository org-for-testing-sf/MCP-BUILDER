---
name: accessibility-markup-review
description: Reviews HTML for common WCAG 2.2 AA failures in names, labels, and keyboard reach. Use when checking a page, a template, or a component snippet for missing alt text, unlabeled controls, empty buttons, or click handlers on non-interactive elements.
version: 1.0.0
author: frontend-platform
license: Apache-2.0
compatibility: HTML5 fragments and full documents; Python 3.11+
metadata:
  category: frontend-quality
  complexity: intermediate
  variety: script-backed
tools:
  - name: scan_markup.py
    type: script
    description: Parses an HTML file and reports missing names, labels, and non-interactive click targets
---

# Accessibility Markup Review

Review server-rendered HTML for the failures that block a keyboard or screen-reader user. The script finds missing names and labels. You decide which of those are real WCAG failures in context.

## When to Use

- When a pull request changes a template, a form, or a list of actions.
- When a page should be checked against WCAG 2.2 AA before release.
- When a user pastes a component snippet and asks for an accessibility pass.
- When an audit names "unlabeled control" or "empty button" and you need the line.

## Procedure

1. **Scan the file:**

   ```bash
   python3 scripts/scan_markup.py assets/sample-page.html
   python3 scripts/scan_markup.py path/to/page.html --json
   ```

   The sample page is intentionally non-compliant. Exit code `1` means findings. Exit code `0` means the scanner found none.

2. **Map each rule** to the failure note in [references/wcag-failures.md](references/wcag-failures.md). Quote the line number from the script.
3. **Fix in the template**, not by hiding the scanner result with `aria-hidden` on a control the user still needs.
4. **Re-scan.** Then check the two things the script cannot see: focus order when CSS reorders the page, and any name that is only computed in client-side JavaScript.

## Rules the scanner reports

| Rule | What it flags |
| :--- | :--- |
| `A11Y-001` | An `html` element with no `lang` |
| `A11Y-002` | An `img` with no `alt` attribute |
| `A11Y-003` | An `input`, `select`, or `textarea` with no label, `aria-label`, or `aria-labelledby` |
| `A11Y-004` | A `button` or link with no text and no accessible name |
| `A11Y-005` | `onclick` on a `div` or `span` |

Hidden inputs (`type="hidden"`) and buttons of type `button`, `submit`, or `reset` are not expected to have a separate label. An empty `alt=""` is allowed and means the image is decorative.

## What still needs a person

- Whether the visible label and the accessible name agree.
- Whether `alt` text repeats a caption that is already next to the image.
- Color contrast, focus rings removed in CSS, and motion.
- Custom widgets (`role="listbox"`, `role="dialog"`) beyond the presence of a name.
