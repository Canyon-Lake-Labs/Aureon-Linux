# Agent coordination

## Roles

- **DeepSeek:** architecture, planning, system/build, performance, integration,
  review, testing, publishing.
- **Claude Sonnet:** applications, visual identity, UI/QML, installer polish,
  review, bug fixing.

## Workflow

1. DeepSeek writes/updates the task in `TASKS.md`.
2. DeepSeek assigns file ownership.
3. Claude works on a branch or isolated directory (`claude/<task>`).
4. Claude reports changed files and tests.
5. DeepSeek reviews the diff, runs tests, and integrates.
6. Both check for conflicts; only one agent edits a file at a time.
7. DeepSeek builds, boots, and install-tests.
8. Update `CHANGELOG.md` and `TASKS.md`.

## File ownership (v1.2)

| Area | Owner |
|---|---|
| `build/`, `scripts/`, `iso/`, `packages/`, `repository/`, `kernel/` | DeepSeek |
| `config/apt`, `config/systemd`, `config/security`, `config/boot` logic | DeepSeek |
| `config/branding` art, `config/kde` visuals, `config/installer` branding/QSS | Claude when available; DeepSeek interim |
| `software/lib/aureonlib` | DeepSeek |
| `software/cli` | DeepSeek |
| `software/applications/*` | Claude when available; DeepSeek interim |
| `software/debian` | DeepSeek |
| `docs/`, `instructions/` | Both; DeepSeek final review |

## Branches

- `main` is always buildable.
- Claude: `claude/<task>`.
- DeepSeek: `deepseek/<task>` for risky changes, otherwise small commits on main.
- Merge only after tests.

## Conflict rules

- Do not edit a file another agent is editing.
- If a conflict occurs, DeepSeek resolves and records it in `CHANGELOG.md`.
- Never force-push shared history.

## Status markers in TASKS.md

`TODO` · `IN PROGRESS` · `REVIEW` · `BLOCKED` · `DONE`

## Current blocker

Claude CLI unauthenticated. Sonnet unavailable. Claude tasks are `BLOCKED`;
DeepSeek may implement them but must credit the actual author.
