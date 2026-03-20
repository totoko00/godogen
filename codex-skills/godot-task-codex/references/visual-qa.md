# Visual Quality Assurance

Analyze game screenshots against the visual reference. Two modes based on scene type.

## Static Mode

For scenes without meaningful motion (decoration, terrain, UI). Two images: reference + one game screenshot.

```powershell
New-Item -ItemType Directory -Force visual-qa | Out-Null
$n = (Get-ChildItem visual-qa -Filter *.md -ErrorAction SilentlyContinue | Measure-Object).Count + 1
python $SKILL_DIR/scripts/visual_qa.py `
  --context "Goal: ...`nRequirements: ...`nVerify: ..." `
  reference.png screenshots/{task}/frame0003.png > "visual-qa/$n.md"
```

Pick a representative frame (not the first — often has init artifacts).

## Dynamic Mode

For scenes with motion, animation, or physics. Reference + all frames at **2 FPS cadence** — every Nth frame where N = capture_fps / 2.

```powershell
# Example: captured at --fixed-fps 10 -> step=5, select every 5th frame
New-Item -ItemType Directory -Force visual-qa | Out-Null
$n = (Get-ChildItem visual-qa -Filter *.md -ErrorAction SilentlyContinue | Measure-Object).Count + 1
$step = 5
$i = 0
$frames = Get-ChildItem "screenshots/{task}/frame*.png" |
  Sort-Object Name |
  Where-Object { $script:i++; (($script:i - 1) % $step) -eq 0 } |
  Select-Object -ExpandProperty FullName
python $SKILL_DIR/scripts/visual_qa.py `
  --context "Goal: ...`nRequirements: ...`nVerify: ..." `
  reference.png $frames > "visual-qa/$n.md"
```

Gemini handles 60+ images well in a single request. On non-PowerShell shells, use the equivalent directory creation, file counting, and frame selection commands.

## --context

Pass the task's **Goal**, **Requirements**, and **Verify** from PLAN.md. The QA has two objectives:
1. **Quality verification (primary):** visual defects, bugs, implementation shortcuts — problems regardless of what the task asked for.
2. **Goal verification (secondary):** does the output match what was requested?

## Common

- Output: markdown report with verdict (`pass`/`fail`/`warning`), reference match, goal assessment, per-issue details
- Severity: `major`/`minor` = must fix; `note` = cosmetic, can ship
- Caller saves stdout to `visual-qa/{N}.md` (sequential) — committed as test evidence
- Requires `GEMINI_API_KEY` or `GOOGLE_API_KEY` in environment
- Depends on the packages in `scripts/requirements.txt`

## Handling Failures

When verdict is **fail**, treat the issues as user feedback — VQA is usually accurate. Read each issue and act:

- **Fixable** (placement, scale, materials, spatial bugs, clipping, z-fighting, animation logic) — fix it, re-capture, re-run VQA.
- **Unfixable from here** (wrong assets, wrong approach, architectural mismatch) — stop. Report failure to the orchestrator with the VQA issues so it can replan or change assets.

Max 3 fix-and-rerun cycles. If still failing after 3, the root cause is upstream — report all remaining issues to the orchestrator.
