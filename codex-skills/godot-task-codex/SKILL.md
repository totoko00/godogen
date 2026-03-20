---
name: godot-task-codex
description: Execute one PLAN.md task inside a Godot 4 project by generating scenes and scripts, validating the project, capturing evidence, and running visual QA. Use when Codex receives a single task block with Targets, Goal, Requirements, and Verify fields, or when a Godot task needs file-level implementation plus screenshot-based verification.
---

# Godot Task Codex

Implement one Godot task with a tight build-test-capture loop. Favor project-level validation and visual evidence over "looks done" guesses.

## Execution Model

- Treat the directory containing this `SKILL.md` as `$SKILL_DIR`.
- Work from the Godot project root.
- Read `MEMORY.md` before starting, and append any durable discoveries before finishing.
- Load references progressively instead of front-loading everything.
- Install the packages in `scripts/requirements.txt` before using automated visual QA.
- If you need class docs, bootstrap `doc_api/` with `python $SKILL_DIR/scripts/ensure_doc_api.py`.

## Load Map

| File | Read when |
|------|-----------|
| `references/quirks.md` | Before writing code |
| `references/gdscript.md` | Before writing code |
| `references/scene-generation.md` | Any target includes `.tscn` |
| `references/script-generation.md` | Any target includes `.gd` |
| `references/coordination.md` | Targets include both scene and script files |
| `references/test-harness.md` | Writing `test/test_*.gd` |
| `references/capture.md` | Capturing screenshots or video |
| `references/visual-qa.md` | Running automated screenshot QA |
| `doc_api/_common.md` | Looking up a familiar Godot class |
| `doc_api/_other.md` | Looking up a less common Godot class |
| `doc_api/<ClassName>.md` | Reading one class in detail |

## Workflow

1. Read the task block and inspect `Targets`.
   Infer whether you are generating scenes, scripts, or both.
2. Import assets before scene generation.
   Run the Godot import step whenever textures, GLBs, or other resources were added or changed.
3. Generate scenes before scripts when both are required.
   Scene builders create the node hierarchy that runtime scripts attach to.
4. Generate scripts.
   Keep `extends`, node names, and signal contracts aligned with `STRUCTURE.md`.
5. Validate the whole project.
   Run a full headless parse check and fix errors until clean.
6. Write the test harness.
   Make the `Verify` requirement observable in screenshots and console assertions.
7. Capture screenshots or video evidence.
   Use representative camera angles and enough frames to prove the task works.
8. Run visual QA when the task has visible output and `reference.png` exists.
   Treat failed reports as real feedback unless you can prove the report is irrelevant.
9. Save evidence and report clearly.
   Name the screenshot folder, identify the best frames, and mention the VQA report path or why QA was skipped.

## Iteration Rule

- Keep iterating while the fixes are converging.
- Stop early when you are repeating the same kind of change without improving the result.
- After three visual-QA failure cycles, assume the root cause is upstream unless the fix is obvious.

## Platform Notes

- `references/capture.md` includes both Windows and Linux examples. Prefer the variant that matches the current machine.
- If GPU-backed video capture is unavailable, still capture static or short dynamic screenshots and report the limitation instead of pretending the presentation task passed.

## Final Report Format

- Screenshot path: `screenshots/<task_folder>/`
- Best frames: list the filenames that best demonstrate the result
- Frame notes: one short line per chosen frame
- VQA report: `visual-qa/<N>.md` or `skipped`
- On failure: what is still wrong, what you tried, and your best root-cause hypothesis

## Notes

- Use project-wide validation, not single-file confidence.
- Prefer explicit screenshots and assertions to hand-wavy completion claims.
- Keep scene generation, script generation, and test capture tightly ordered so later fixes are based on the actual running project.
