# interior-portfolio

Interior design portfolio for edenwaldman.com. Static HTML/CSS/JS, no build step.

- `site/` is the published folder (GitHub Pages deploys it with `.github/workflows/pages.yml`).
- `site/css/tokens.css` holds every design token. `site/design-system/` is the reference page.
- Everything scales with page width (1u = 1px at 1440). Below 768px the mobile layout takes over.
- `tools/` has the Playwright checks used while building.

Source of truth for the design: Figma file "3D Portfolio", frame "Project" (24:30).

## Working rules (agreed with Eden)

- One section at a time, built exactly from Figma, then wait for approval.
- After finishing a section: ask for the materials that are still missing (originals, exports), and flag any image that has to be replaced soon because its resolution is too low. Never silently crop a screenshot.
- Design iterations (options to compare) are made as artifacts, not on the site.
- Small changes go straight to the live site without asking; Eden checks them there.
- Do not open Figma (its calls are limited). Work from the references and files Eden uploads in the chat.

## Decided for later

- When "Reviving Yafo Road" is a finished project: on phones, the works page should scroll until that project is at the top of the screen. White space under the footer is fine. The mobile footer itself stays as it is.
