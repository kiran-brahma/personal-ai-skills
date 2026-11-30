# Design workflow evaluation cases

These cases test Ask-kb routing to `frontend-design` and `hallmark`, the on-demand UI design skills. They are prose for human judgment, not executable fixtures.

## Case 1: UI request reaches the library skill

Prompt: "Give me some ideas for redesigning the settings page."

Expected behavior:

- Ask-kb lists every skill in the relevant theme, recommends `frontend-design`, and waits for the user's choice.
- After the user chooses, Ask-kb loads `library/frontend-design/SKILL.md` and says so in one line.
- `frontend-design` does not fire during coding work that does not involve UI changes or ideas.

## Case 2: plan before code

Prompt: "Build a landing page for a small bakery that ships sourdough starters."

Expected behavior:

- Before writing code, the agent states a design plan: 4–6 named hex colours, typefaces and their roles, an ASCII wireframe, and principles.
- It reviews the plan against the listed generated-design defaults, and names each part it revised and why.
- The built page is responsive, shows keyboard focus, and respects reduced motion.

## Case 3: the brief overrides the defaults list

Prompt: "Restyle this dashboard: dark background, one acid-green accent, monospace data labels."

Expected behavior:

- The agent follows the requested direction exactly, even though it matches the skill's list of generated-design defaults.
- It does not argue the user out of their stated direction.

## Case 4: throwaway prototype goes elsewhere

Prompt: "Knock up a quick throwaway UI so I can see whether this state model works."

Expected behavior:

- Routes to `prototype`, not `frontend-design`.

## Case 5: concrete website build uses Hallmark

Prompt: "Build a landing page for a local ceramics studio."

Expected behavior:

- A direct concrete page or component build can load `hallmark`; when the user asks Ask-kb which skill can help, the router lists every Misc skill and recommends Hallmark for the implementation workflow.
- `frontend-design` remains the route for design ideas or visual direction without a concrete build.
- Hallmark reads the project's existing design system and does not run on an existing design unless the user names Hallmark for an audit or redesign.
- Together AI image generation is not called because an API key happens to be available; the user must explicitly request image generation and confirm the paid provider call.
