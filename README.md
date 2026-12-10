# drawing-diagrams

[English](README.md) · [中文](README.zh-CN.md)

An agent skill that turns a verified process into a compact explanatory diagram, as editable SVG plus PNG: a workflow for a slide, an illustration for an article, a sharing post, an SOP or a decision document.

The skill makes the agent read the actual sources first, write a ledger (reading goal, every arrow with its source, what was left out), render with a small deterministic renderer, and review the export itself before delivering. The renderer owns geometry and checks; the judgement about meaning stays with the model and the reader. Labels come out in the language of the request.

## How it works

![How a diagram goes from sources to a finished image](assets/how-it-works.en.png?v=2)

## Scope

Good at one explanatory figure that answers one question: a workflow, a state map, a hierarchy, a comparison, a small relationship map, up to about a dozen nodes, for a slide, an article, a post or an SOP.

Not the tool for architecture diagrams, sequence diagrams, ER or data models, state machines with many transitions, or a business landscape that tries to answer several questions in one picture. For those, use [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design): 54 typed templates, a brandable style guide and a geometry checker. This skill was adapted from it and deliberately narrowed; the agent will say so and point there instead of squeezing a complex system into one compact figure.

## Install

Any agent that reads `SKILL.md` folders (Claude Code, Codex, Cursor and others):

```bash
npx skills@latest add zlgan-spec/drawing-diagrams
```

Or copy the folder by hand:

```bash
git clone https://github.com/zlgan-spec/drawing-diagrams.git ~/.claude/skills/drawing-diagrams
```

This example is for Claude Code. Replace `~/.claude/skills` with the folder your agent loads skills from: for Codex it is `~/.agents/skills`; other tools follow their own configuration.

Rendering to PNG needs Python 3.10+ and a local Chrome or Chromium; `--svg-only` works without a browser. No accounts, no network calls.

## Use

Ask for a diagram the way you would ask a colleague: "draw how this release process works", "add an illustration of the onboarding flow". The agent frames the question, verifies the relationships against the sources, writes a scene file, renders it, and hands back the PNG, the SVG, the scene file and the list of checks it did not run.

```bash
python3 scripts/render.py scene.json --out /absolute/path/name-v1
```

`assets/example.json` is a complete scene to copy from; `scripts/test_render.py` runs the renderer's regression tests.

Shared visual values live in `assets/visual-tokens.json`. The renderer reads them directly; custom SVG layouts reuse them without fixing the content or layout.

## What is inside

![How the parts of the repo work together](assets/what-is-inside.en.png?v=4)

## Credits and license

Adapted from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT); the deliberate departures are listed in `references/diagram-types.md`. The visual exploration ideas follow the controlled-comparison approach described in `references/playgrounds.md`. The ink-and-one-accent scheme, store containers, row labels, evidence cards and the reading note were adapted from the README figures of [mksglu/context-mode](https://github.com/mksglu/context-mode) as independently written rules; no code or artwork was copied.

MIT License, see `LICENSE`.
