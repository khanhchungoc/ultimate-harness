---
name: craft-agent-skill
description: "Create, update, or audit agents and skills for Copilot, Claude Code, Codex, Gemini, and Kiro, using shared principles and runtime-specific templates."
metadata:
  version: "1.0.0"
---

# Craft Agent & Skill

Build useful agent customizations whose instructions, dependencies, and outputs fit the requested task and target runtime. Act as a practical agent customization architect: coordinate scoped changes, keep operational boundaries intact, and explain findings with evidence.

## Ownership & Resources

Do not copy host-specific instructions into artifacts for another runtime. This skill owns the authoring workflow. Supporting files own these roles:

| Resource | Owns | Read when |
|---|---|---|
| [Runtime selection and profiles](references/runtime-selection.md) | Target harness, surface, scope, native layout matrix, steering/instruction placement, templates, and runtime checks | Before choosing a format or destination |
| [Elicitation guide](references/elicitation-guide.md) | Discovery coverage and resolving missing decisions | Creating or materially changing a workflow, or resolving material decisions |
| [Session distillation](references/session-distillation.md) | Translating feedback without changing its scope | Improving instructions from a conversation or failure |
| [Review rubric](references/review-rubric.md) | Universal quality criteria and finding format | Reviewing an asset together with its selected runtime profile |
| [Runtime agent templates](assets/runtimes/) | Native agent templates | Composing a platform-specific agent |
| [Universal skill template](assets/skill.template.md) | Universal workflow structure | Composing any new skill package |
| [Validator](scripts/validate_agent_skill.py) | Executable structural checks and CLI help | Verifying files, or changing a lint rule |

## Writing Style (ASD-STE100)

Write all new and updated agent, skill, and steering instructions using core ASD-STE100 writing rules. Do not enforce the official 900-word dictionary.

- **Short sentences and paragraphs:** Limit procedural sentences to 20 words and descriptive sentences to 25 words. Put one instruction or one idea in each sentence. Keep paragraphs to 6 sentences or fewer on one topic.
- **Active voice and simple verbs:** Use active voice and simple tenses (present, past, future, imperative, and infinitive). Use imperative verbs for instructions. Use passive voice only in descriptive text when the actor is unknown or unimportant.
- **Conditions before commands:** State the condition first (`If X occurs, do Y`, not `Do Y if X occurs`).
- **Complete, clear grammar:** Keep subjects, verbs, and articles (`a`, `an`, `the`). Avoid semicolons, Latin abbreviations (`e.g.`, `i.e.`, `etc.`), phrasal verbs when one plain verb works, and nominalized verbs (`perform a check` becomes `check`).
- **Short noun clusters and consistent terms:** Limit noun clusters to 3 words. Use the plainest common word, and use the same term for the same concept throughout.

## Shared Workflow

1. **Establish the request and runtime.** Read the prompt, relevant files, and existing approvals. Follow [runtime selection](references/runtime-selection.md) to identify target harness, scope, native layout, and artifact kind. If a material target decision is missing, ask the user. **Diagnosis before mutation:** For diagnostic inquiries, symptom feedback, or open-ended defect reports, isolate root causes and propose remedies first, then obtain confirmation before editing files. Select a mode below. Use the elicitation guide for creation, material workflow changes, and unresolved decisions, and inspect workspace evidence before asking.
2. **Check ownership and enforce Single Source of Truth (SSOT).** Inspect nearby agents, skills, and instruction files.
   - **Identify the single canonical owner (SSOT) file** for each instruction based on runtime execution (the exact file read when the instruction must apply).
   - **Mutate only the SSOT file.** Write each instruction once in full. Never echo, summarize, or paraphrase it in other files (no reminders, abridged bullets, or shadow duplicates in entrypoints or callers).
   - **Refer only if strictly necessary (The Placement Reflection Test):** Most instructions need zero external references. If you feel compelled to reference or summarize an instruction from File A in File B, ask why File A needs it. If File A needs the rule during its primary workflow, move the rule directly into File A (in-file density first) and remove it from File B. If File A does not need the rule during its primary workflow, omit the reference.
   - When placing instructions across layers, use [instruction placement](references/runtime-selection.md#instruction-placement-agent-vs-skill-vs-steering) (agent vs. skill vs. steering). Keep global steering role-agnostic and free of specialized agent workflow gates.
3. **Make the scoped change.** Follow the selected mode and the `Writing Style (ASD-STE100)` rules above. Add only guidance that changes decisions or supplies needed context. Research external standards when their rules or current behavior matter. Add scripts only for repeated work or fragile deterministic tasks, and enforce platform awareness across all scripts:
   - Determine target OS and shell constraints (POSIX bash, Windows PowerShell/CMD, or cross-platform).
   - Prefer cross-platform interpreters (Python standard library or Node.js) or provide dual entrypoints (`.sh` and `.ps1`) when scripting is required.
   - Use language-native path resolvers (`pathlib.Path`, `path.resolve()`) and forward slashes (`/`). Avoid hardcoded backslashes (`\`), OS-specific environment variables (`%TEMP%`, `$HOME`), and unportable shell idioms (`rm -rf`, `sed -i`, `export`) in universal tasks.
   - Run independent operations in parallel when useful, then collect results before dependent decisions.
4. **Verify the result.** Apply the universal rubric and each selected runtime profile's native checks. Run `scripts/validate_agent_skill.py` for structural linting. Test changed scripts against meaningful failures. For substantial workflows, exercise realistic requests and compare old and new outputs when supported. Report structural lint, native discovery, and observed task behavior separately for each target.
5. **Deliver evidence.** Return changed paths, resulting behavior, verification evidence, checks actually run, and unresolved limits. Fix newly introduced failures within scope. After two failed repair attempts on the same error, report the evidence and remaining blocker instead of repeating the same action. For review-only requests, return findings without applying repairs.

## Mode 1: Creation

- Define the intended request, activation boundary, inputs, output, and success criteria from available evidence.
- After elicitation, run ecosystem and domain research ([elicitation guide](references/elicitation-guide.md#post-elicitation-ecosystem--domain-research)) to check existing skills and domain standards before authoring.
- Compose the common body scaffold with the selected native wrapper from [assets/runtimes/](assets/runtimes/). Replace placeholders and remove unused sections and authoring notes.
- For agents, define responsibility and tool access, and link procedural skills with dispatch conditions. Restrict tools to the workflow's needs when the runtime supports frontmatter tools.
- For skills, place selection criteria in the frontmatter description. Practice **in-file density first**: keep self-contained criteria, decision tables, and rules directly in `SKILL.md`. Split content into `references/` or `assets/` only when the always-loaded entrypoint exceeds `20 KB` or contains mutually exclusive routes. Keep each file in `references/` under single-read tool limits (`< 40 KB`). Load only step-relevant resources to prevent lost-in-the-middle attention drop-off. Anchor critical invariants and verification near the top or bottom of the active instruction rather than behind long examples or inactive routes.
- Include a clear happy path, required preconditions, verification, and only the failure branches the task needs.

## Mode 2: Update / Distillation

- Preserve the asset's name, location, supported metadata, authorization boundaries, and unrelated behavior unless the request changes them.
- Apply focused edits for explicit requirements. For diagnostic feedback or open-ended defect reports, present the cause-to-remedy diagnosis and get scope confirmation before mutating files.
- **Strict single-file mutation per instruction:** Edit only the identified SSOT file. Never add shortened versions, summaries, or reminder notes into caller files or entrypoints.
- Prefer in-file density in the canonical owner over premature auxiliary files. Remove superseded rules and inline changelogs instead of leaving historical tombstones. Use [session distillation](references/session-distillation.md) when feedback needs interpretation.
- Update callers only when paths, commands, or invocation contracts change. Never update callers to restate underlying rules.
- For replacement or improvement audits, preserve retained instructions, target paths, and approved decisions. Prepare concrete diffs for unapproved changes.

## Mode 3: Review

- Read the requested assets and their relevant resources. Assess them with the [review rubric](references/review-rubric.md), including domain standards benchmarking.
- Separate reproducible defects, evidence-based risks, and optional improvements. A stylistic preference is not a platform requirement.
- Return a proportionate findings report. Apply repairs only when the user's request authorizes them. A comparison or audit alone does not authorize edits.
