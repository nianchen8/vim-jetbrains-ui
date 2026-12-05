# Repository Working Agreement

## Mission

`vim-jetbrains-ui` converts JetBrains `.icls` color schemes into a
dependency-free Vim color scheme and provides explicitly enabled adapters for
JetBrains-like editing UI.

The converter core is the product foundation. The project is not allowed to
become a collection of hidden editor dependencies.

## Architecture Boundary

Keep these layers separate:

```text
Vim
└── plugin core
    ├── internal optional profiles
    └── external integrations
        ├── third-party Vim plugins
        └── language servers/processes
```

Rules:

- The core theme and conversion command must work without Coc, clangd,
  Basedpyright, `vim-cpp-modern`, Python, or Node.js at theme-load time.
- Published users must not need `uv`; it is a development-only tool.
- Python is required only when `:ICls2Vim` is invoked.
- Optional internal profiles may extend Vim behavior only inside their
  supported filetype or visible UI surface.
- External plugins and processes remain independently owned and configured by
  the user unless an integration is explicitly enabled.
- Visual scope is the code-editing and associated LSP UI surface. Statusline,
  tabline, breadcrumbs, scrollbars, and broader IDE chrome require an explicit
  scope change before implementation.
- Never put external plugin group names into the core generated theme.
- External mappings are runtime adapters. They must not be baked into a static
  colorscheme.

Current profile classification:

| Profile | Kind | External dependency |
| --- | --- | --- |
| core mapping | internal core | none |
| `python-enhanced` | internal profile | Vim Python syntax |
| `vim-cpp-modern` | external integration | `bfrg/vim-c-cpp-modern` |
| `semantic-coc` | external integration | Coc, clangd/Basedpyright |

## External Integration Contract

An external integration must be inert until explicitly enabled.

Required lifecycle:

```text
inactive
  -> validate configuration
  -> save affected third-party state
  -> apply only owned mappings
  -> active
  -> detach/theme change/disable
  -> restore saved state
  -> inactive
```

Requirements:

- Detection and activation are separate from installation.
- Do not mutate another plugin's global configuration merely because this
  plugin is present.
- Do not set or replace `g:coc_global_extensions` from plugin code.
- Do not install, uninstall, start, or stop external tools without a direct
  user request.
- Apply operations must be idempotent.
- Use dedicated autocommand groups and clear them before reapplying.
- Save highlight groups before overriding links and restore the saved state
  when disconnected or when another colorscheme becomes active.
- Only release mappings that were actually applied.
- A missing third-party plugin must not break startup.
- Integration commands must use the `ICls2Vim` namespace.
- Internal profiles must also be independently switchable and use filetype or
  buffer-local behavior where applicable.

## Source of Truth

- Conversion and mapping behavior belongs in `src/icls2vim/`.
- Mapping data belongs in `src/icls2vim/data/mappings.json`.
- Generated themes belong in `colors/`.
- Generated reports belong in `reports/`.
- Edit the converter or mapping contract, not generated output by hand.
- External integration metadata must be explicit in the mapping catalog.
- Vim runtime adapters belong under `autoload/icls2vim/`.
- Global `plugin/` code defines commands and lightweight dispatch only.

When generated files change, regenerate them with the documented command and
include them in the relevant atomic commit.

## Development Workflow

Work incrementally and preserve user changes.

1. Inspect the current implementation and the user's requested behavior.
2. Define or update the smallest observable behavior contract.
3. Add a failing test first.
4. Run the targeted test and confirm it fails for the intended reason.
5. Implement the smallest change that satisfies the contract.
6. Run targeted tests until green.
7. Perform a mutation self-check:
   - Break the critical implementation path in a temporary way.
   - Confirm the relevant test fails.
   - Restore the implementation.
8. Run the complete automated and real-Vim acceptance suites.
9. Regenerate derived artifacts and verify the diff scope.
10. Make one atomic commit for one coherent change.

Do not skip red-green testing. Do not claim a visual or integration fix without
an observable acceptance check.

Prefer the least code that fully solves the problem. Do not add abstractions,
configuration switches, compatibility layers, or helper modules without a
current use case and a regression test.

Remove duplicated behavior and redundant wrappers rather than preserving every
past implementation. Prefer the system package manager for shared external
tools when a runtime tool is explicitly required.

## Validation

Run at minimum:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python -m unittest discover \
  -s tests -p 'test_*.py' -v
```

For runtime or visual integration changes, also run a real Vim test that:

- loads the generated theme;
- exercises the relevant third-party group;
- verifies opt-in behavior;
- verifies disconnect and restore behavior.

For semantic changes, run:

```bash
./tools/audit_semantic.py \
  tests/fixtures/semantic_audit.cpp \
  tests/fixtures/semantic_audit.py
```

Add `--semantic` to `./tools/accept_theme.py` when the active environment has
the required Coc and language-server setup.

## Git and Releases

- Keep commits atomic and intention-revealing.
- Do not rewrite history or use destructive Git commands unless explicitly
  requested.
- Do not push, force-push, or create release tags without a direct user
  request.
- Before tagging, update version metadata, changelog, acceptance notes, and
  validated generated assets.
- A release tag must point to a clean, verified commit.
- Preserve unrelated worktree changes.

Suggested commit scopes include `render`, `mapping`, `integration`, `vim`,
`docs`, and `release`.

## Environment Rules

- This project is commonly used from Termux and Arch PRoot.
- Termux and PRoot have separate HOME, Vim runtime, Coc extensions, Node.js,
  and language-server installations.
- Terminal text is rendered by the host Termux terminal; Arch fontconfig does
  not control the visible terminal Vim glyphs.
- Do not assume a command installed in Arch exists in Termux or vice versa.
- Never copy or overwrite Termux-only patched fonts without explicit approval.

## Safety

- Never print `.env` values, cookies, tokens, credentials, or other secrets.
- Inspect environment files by key names or redacted structure only.
- Use temporary locations for diagnostic copies.
- Do not create duplicate persistent backups. Prefer one explicit backup only
  when the user requests it.
- Do not modify user configuration outside the repository unless the request
  explicitly includes that environment.

## Definition of Done

A task is complete only when:

- behavior matches the user's stated scope;
- dependency and environment isolation are preserved;
- targeted tests are green;
- full tests and relevant real-Vim checks pass;
- generated files are current;
- no unrelated changes are included;
- the worktree state and any unpushed commit or tag are reported accurately.
