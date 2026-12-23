# interior-portfolio

Interior design portfolio for interior.edenwaldman.com. Static HTML/CSS/JS, no build step.

- `site/` is the published folder (GitHub Pages deploys it with `.github/workflows/pages.yml`).
- `site/css/tokens.css` holds every design token. `site/design-system/` is the reference page.
- Everything scales with page width (1u = 1px at 1440). Below 768px the mobile layout takes over.
- `tools/` has the Playwright checks used while building.

Source of truth for the design: Figma file "3D Portfolio", frame "Project" (24:30).
