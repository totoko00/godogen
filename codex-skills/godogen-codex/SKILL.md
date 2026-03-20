---
name: godogen-codex
description: Plan, scaffold, assetize, and drive end-to-end Godot 4 game generation from a natural-language description. Use when Codex needs to create or substantially update a complete Godot project, resume a godogen-style project from PLAN.md/STRUCTURE.md/MEMORY.md, or coordinate PLAN.md task execution by handing task blocks to $godot-task-codex.
---

# Godogen Codex

Drive a godogen-style Godot pipeline inside Codex. Keep planning and execution separate, but adapt Claude-specific handoffs to Codex threads or a same-thread fallback.

## Execution Model

- Treat the directory containing this `SKILL.md` as `$SKILL_DIR`.
- Read reference files only when you reach their stage.
- Prefer one orchestrator thread plus a fresh Codex thread per task using `$godot-task-codex`.
- If a fresh thread is unavailable, stay in the current thread but narrow context to the current task block, `STRUCTURE.md`, `MEMORY.md`, and only the references needed for that task.
- Interpret upstream `Skill(skill="godot-task")` calls as "invoke `$godot-task-codex` with the exact task block."

## Prerequisites

- Ensure `godot` is on `PATH`.
- Ensure `python` is available.
- Install the packages in `scripts/requirements.txt` before using asset generation or visual QA.
- Set `GOOGLE_API_KEY` or `GEMINI_API_KEY` for image generation and visual QA.
- Set `TRIPO3D_API_KEY` only when generating GLBs.
- Install `ffmpeg` if the plan includes the presentation-video task.

## Load Map

| File | Read when |
|------|-----------|
| `references/visual-target.md` | Generating `reference.png` and initial art direction |
| `references/decomposer.md` | Writing or rewriting `PLAN.md` |
| `references/scaffold.md` | Writing `STRUCTURE.md`, `project.godot`, stubs, or rebuilding architecture |
| `references/asset-planner.md` | Planning or regenerating assets under a budget |
| `references/asset-gen.md` | Running the image / GLB toolchain |

## Pipeline

1. Resume if `PLAN.md` already exists.
   Read `PLAN.md`, `STRUCTURE.md`, and `MEMORY.md`, then continue at the next ready task.
2. For a fresh run, generate a visual target.
   Read `references/visual-target.md` and `references/asset-gen.md`, create `reference.png`, and initialize `ASSETS.md` with the art-direction line.
3. Decompose the game into a task DAG.
   Read `references/decomposer.md` and write `PLAN.md`.
4. Design the project skeleton.
   Read `references/scaffold.md` and write `STRUCTURE.md`, `project.godot`, scene-builder stubs, and script stubs.
5. Plan and generate assets when the user supplies a budget or when the plan clearly needs bespoke art.
   Read `references/asset-planner.md` and `references/asset-gen.md`, then update both `ASSETS.md` and the task-level asset assignments in `PLAN.md`.
6. Normalize every task block before execution.
   Fill `Status` with one of `pending`, `in_progress`, `done`, `done (partial)`, or `skipped`.
   Fill `Targets` with concrete project-relative files that should change.
7. Show the user a concise project summary before execution.
   Include the game name and numbered tasks.
8. Execute ready tasks one at a time.
   Mark the chosen task `in_progress`.
   Hand the exact task block to `$godot-task-codex`.
   Update `PLAN.md`, `MEMORY.md`, and any touched project files based on the result.
   Commit after each materially completed task.
9. Keep the blast radius small when a task fails.
   Replan, resaffold, or regenerate assets if the failure is upstream.
   Escalate only when you cannot determine the right next move.
10. End with a completion summary and confirm the final presentation-video task is included.

## Task Handoff

Pass the task block verbatim. Include the current project root, plus any file paths the executor needs:

```text
Use $godot-task-codex in this Godot project.

Project root: <absolute or repo-relative path>
Task block:
## N. Task Name
- **Status:** in_progress
- **Targets:** scenes/main.tscn, scripts/player_controller.gd
- **Goal:** ...
- **Requirements:** ...
- **Verify:** ...
```

## Outputs To Maintain

- `PLAN.md` for task state and dependencies
- `STRUCTURE.md` for architecture and scene/script mapping
- `ASSETS.md` for art direction and generated asset inventory
- `MEMORY.md` for discoveries, workarounds, and failed approaches worth preserving
- `reference.png` for visual grounding

## Notes

- Keep task counts low unless a feature has genuine algorithmic risk.
- Never ignore a failed visual-QA result from the executor. Either fix upstream causes or surface the blocker.
- Preserve the original godogen discipline: readable Godot scenes, explicit architecture, and visible verification evidence instead of "code only" completion.
