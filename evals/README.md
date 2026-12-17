# Magic Hour Skills Offline Evals

Zero-credit, zero-dependency validation and routing benchmark suite for `magichourhq/skills`.

## What it checks

1. **Skill frontmatter and hygiene (`skills/*/SKILL.md`):** Valid YAML frontmatter, `name` matches folder name, non-empty trigger `description`, and no hardcoded credentials.
2. **Plugin and extension manifests:** Valid JSON syntax, relative asset/skill paths, and `https://mcp.magichour.ai/` endpoints across Claude Code, Codex, Cursor, and Gemini CLI manifests.
3. **Local link integrity:** Relative Markdown links across `README.md`, `docs/*.md`, and `skills/*/SKILL.md` resolve to files in this repository.
4. **Routing and guardrail benchmark (`evals/cases.json`):** 15 realistic user prompts checking that the expected skill ranks in the top 3 matches across all skill descriptions and documents the required Magic Hour tools, CLI/API routes, and safety guardrails.

## Run locally

```sh
python3 evals/run_evals.py
```

The runner uses the Python 3 standard library only and spends zero Magic Hour credits.

## Optional CI workflow

Add `.github/workflows/evals.yml` (requires GitHub `workflow` token scope) to run on every pull request and push to `main`:

```yaml
name: Evals
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  offline-evals:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.12"
      - run: python3 evals/run_evals.py
```
