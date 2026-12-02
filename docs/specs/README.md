# Specs

What F1 Toggle must do, as numbered requirements. The offline tests in `tests/` name the IDs they check
(`python tests/run_all.py`); `spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github,
`ci/README.md`, section "Specs"), and the CI build runs it with `spec-check: strict`.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**HIDE-012**~~ Retired in 1.1.0.0, replaced by HIDE-031.`); its number is never used again.

| File | Area | IDs |
|------|------|-----|
| [hiding.md](hiding.md) | Hiding F1 help entries: the InputBinding hooks, which events are tracked, hiding and showing | `HIDE-` |
| [list.md](list.md) | The list of entries: which actions are listed, their labels and their order | `LIST-` |
| [page.md](page.md) | The "F1 help entries" section in ESC > Settings > General | `PAGE-` |
| [file.md](file.md) | The settings file `modSettings/FS25_F1Toggle/F1Toggle.xml` | `FILE-` |
| [console.md](console.md) | The console commands `f1tList` and `f1tShowAll` | `CMD-` |
| [modmux.md](modmux.md) | The switches on ModMux's LIVE tab | `LIVE-` |
| [package.md](package.md) | modDesc, texts, shipped files, loading and leaving a savegame, multiplayer | `PKG-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
