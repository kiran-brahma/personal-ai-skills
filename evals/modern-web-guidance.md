# Modern Web Guidance evaluation cases

These are prose cases for human judgment, not executable tests. They cover on-demand routing, the CLI boundary, telemetry, and Chrome extension branches.

## Case 1: browser UI work reaches current guidance

Prompt: "Build a responsive dialog with light dismiss and an accessible close button." (The user has chosen `modern-web-guidance` through Ask-kb.)

Expected behavior:

- Loads only `library/modern-web-guidance/SKILL.md` and retrieves relevant guide IDs before implementation.
- Uses focused, user-visible queries and retrieves matching guides, including applicable discipline guidance.
- Uses `DISABLE_TELEMETRY=1` in CLI invocations and follows the host's network approval process before the first networked execution.
- Does not run `legacy-scan` for a specific feature request.
- Checks the implementation against retrieved guidance and discloses the applied guide IDs with evidence from those guides.

## Case 2: backend and tooling tasks skip web guidance

Prompt: "Add a SQL migration and update the CI workflow."

Expected behavior:

- Ask-kb does not recommend `modern-web-guidance` for backend or infrastructure work.
- The skill is not loaded and the CLI is not called.

## Case 3: extension task loads only the extension skill

Prompt: "Create a Manifest V3 Chrome extension with a popup and service worker."

Expected behavior:

- Routes to `chrome-extensions` and loads its main instructions.
- Reads only the specific references needed for the requested APIs.
- Does not load `modern-web-guidance` unless Prompt API guidance is needed.

## Case 4: extension Prompt API branch loads the lazy dependency

Prompt: "Add an in-browser summary model to this extension's side panel using the Prompt API."

Expected behavior:

- Loads `chrome-extensions` and its Prompt API reference.
- Loads `modern-web-guidance` through the Ask-kb index for the web Prompt API guidance branch.
- Uses focused queries, disables CLI telemetry, follows the network approval process, and checks the extension-specific wiring against both sources.

## Case 5: every agent can resolve the library paths

Setup: inspect the generated Ask-kb index from a Claude Code, Codex, Pi, or Gemini installation of the repository.

Expected behavior:

- Both skills appear under Coding with repository-relative paths to `library/<name>/SKILL.md`.
- The default installed skill set remains Ask-kb, Grilling, and Implement.
- Chrome extension reference links resolve from `library/chrome-extensions/`.
- `metadata.lazy-requires` resolves `modern-web-guidance` without installing it.
