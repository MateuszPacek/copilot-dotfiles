<!-- workflow-kit:start -->
## Workflow kit
In any repo with a `workflow/` folder, use `/flow` (skill `workflow-manager`) and read `workflow/state.md` first. Ask instead of assuming. Never push to the default branch or merge.
Use only the user's approved Claude subscription authentication route. Never use or ask for an Anthropic API key. If a session warning says an API credential is set, tell the user first.
In a `README.md`, mention every document, diagram, requirement, template, folder or other file of the same repository as a relative Markdown link, with the heading anchor when the mention is about a section, diagram or requirement. Keep things outside the repository as code text. After a README change, run `python3 -I ~/.claude/skills/doc-review/check_readme_links.py` from the repository root and fix every error.
<!-- workflow-kit:end -->
