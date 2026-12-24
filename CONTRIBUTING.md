# Contributing

Thanks for helping improve **Web Audit Skills** — a collection of [Agent Skills](https://agentskills.io) maintained by [MGH.CO](https://mghdotco.ir).

## Ground rules

1. **Every skill must follow the [Agent Skills specification](https://agentskills.io/specification):**
   - `SKILL.md` with YAML frontmatter starting on line 1
   - required fields: `name` (must equal the folder name) and `description` (say *what it does* and *when to use it*)
   - body under 500 lines — put long checklists in `references/` and code in `scripts/`
2. **Zero-dependency scripts only.** Python standard library or plain `curl` — no pip installs, no API keys, no paid services. The PageSpeed Insights API must be used keyless.
3. **Consistent report format.** Findings use `PASS` / `WARN` / `FAIL` and remediation items are prioritized `P0` (critical) → `P2` (cosmetic).
4. **Run the validator before pushing:**

   ```bash
   python3 scripts/validate.py
   ```

## Adding a skill

```
skills/<skill-name>/
├── SKILL.md          # required
├── references/       # optional deep checklists, loaded on demand
└── scripts/          # optional self-contained helpers
```

Then add a row to the table in `README.md`.

## Reporting issues

Open an issue with: the URL being audited (if relevant), the agent you used (Claude Code, Codex, Cursor…), and what the skill produced vs. what you expected.
