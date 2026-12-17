---
name: efinity-vcs
description: "Keep an Efinity project clean in git: what to commit, readable diffs of project and peripheral XML, and upgrade-only changes. Use before any commit or after opening a project in a newer Efinity."
---

# efinity-vcs

Keep an Efinity project clean in git: what to commit, readable diffs of project and interface XML, and spotting upgrade-only changes.

## Commit / ignore
| Commit | Ignore |
|---|---|
| `<project>.xml`, `<project>.peri.xml`, SDC files, `ip/*/settings.json`, RTL, debug profile files if used | `outflow/`, `work_*/`, firmware `build/`, RISC-V IDE `.metadata/` and `ideconfig.properties` (machine-specific paths), `.agent-cache/` |

## Steps
1. Check `.gitignore` covers the Ignore column; add missing lines.
2. Before a commit, show `git status` and flag generated files that are staged.
3. For `*.peri.xml` diffs, describe each change as `block.setting: old -> new` instead of raw XML.
4. After opening the project in a newer Efinity: project files are not backward compatible. If `<project>.xml` changed only in version fields and paths, revert it unless the user wants to upgrade.
5. Before moving the project to another path or PC, delete `.metadata/` and `ideconfig.properties` from the IDE workspace.

## Related
efinity-interface, efinity-project-map.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p14, p270); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p11, p24).
