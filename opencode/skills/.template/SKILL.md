---
name: Skill template
description: Example structure. Rename the folder to create a real skill using this format.
---

# Template

This folder is hidden (its name starts with a dot), so OpenCode ignores it and it is not listed as an active skill.

## Creating a real skill

1. Copy this folder and give it a kebab-case name, for example `git-release`:
   ```
   skills/git-release/SKILL.md
   ```
2. Update `name` and `description` in the frontmatter. The description is what the model sees when deciding whether to load the skill.
3. Write the concrete steps below it.
4. If the skill needs supporting files, keep them next to `SKILL.md` (`scripts/`, `references/`, `templates/`) and reference them with relative paths.

## Frontmatter

- `name`: display name (optional).
- `description`: when the skill should be used (highly recommended).
- `metadata.opencode/autoinvoke: false`: hides the skill from the model's list, but it remains available by ID.
