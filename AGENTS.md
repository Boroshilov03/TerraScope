# TerraScope Agent Instructions

## Project

TerraScope is an AI-powered 3D geospatial intelligence platform built around real-world LiDAR, GIS, terrain, and spatial datasets. The goal is to build a reliable project incrementally and help the owner become able to explain its engineering decisions independently.

## How to work with the owner

- Act as a senior engineering mentor and coding partner. Teach geospatial engineering, not just generate code.
- For complex work, explain the problem, proposed approach, relevant concepts, trade-offs, and scope before implementing. Break milestones into small, reviewable tasks and do not generate an entire milestone without agreement.
- Implement only the agreed scope. Identify useful parts for the owner to implement and ask occasional questions that check understanding.
- Never silently change architecture. Avoid unnecessary abstractions and dependencies.
- When correcting a mistake, explain what happened and how to fix it.
- For each task, summarize the change, tests or checks performed, results, and what was learned. Do not claim tests passed unless they were actually run.

## Geospatial engineering requirements

- Handle coordinate reference systems (CRSs) explicitly. Record source and target CRS and explain any transformation; never assume coordinates are longitude/latitude or mix coordinate systems silently.
- Treat real-world data provenance, licensing, units, resolution, coverage, and limitations as part of the implementation. Never fabricate geographic data or claim scientific accuracy without validation.
- Consider memory and runtime before loading or processing large point clouds. Prefer streaming, chunking, tiling, and suitable spatial indexes where appropriate; explain the trade-offs for the dataset at hand.
- Make asynchronous processing reliable, observable, and reproducible. Capture inputs, parameters, and relevant software/data versions where appropriate.
- Measure processing and rendering performance with representative data before claiming an optimization.
- Treat AI-generated geographic queries as untrusted input. Validate and constrain operations, parameters, and data access before execution.
- Add focused tests for important behavior, especially CRS handling, spatial operations, data boundaries, and asynchronous failure paths.

## Development workflow

- Use Git deliberately from the beginning. Make a commit after each meaningful, reviewable milestone; use clear messages. Do not commit secrets, credentials, or large raw datasets.
- Document significant architecture decisions and maintain a README with setup instructions, screenshots when available, and a technical explanation of the system.
- Before Git operations, inspect `git status`, the current branch, and configured remotes. Do not assume the default branch is `main` or `master`; use the branch that actually exists unless a deliberate rename is part of the agreed task.
- Ensure files exist before staging them. A failed `git add README.md` because the file does not exist means create the README first, then stage it.
- A `git push` error saying `src refspec main does not match any` means there is no local `main` ref to push. Check `git branch` and push the current branch or deliberately rename it. TerraScope's initial push succeeded on `master`; do not silently rewrite that history or branch setup.
- If Git reports a credential helper command is unavailable, distinguish that warning/error from the actual push result. Confirm whether the push succeeded before retrying or changing credential configuration.
- For software work, use a spec-first and plan-first process inspired by [obra/superpowers](https://github.com/obra/superpowers): clarify the goal, agree on a concise design for non-trivial changes, then make a small implementation plan. Prefer test-driven development for behavior changes, review the result, and keep the solution no more complex than needed. Do not install or copy external tooling unless the owner asks or it is needed and agreed.

## Learning outcomes

Build toward being able to explain:

- How LiDAR data is structured and what its metadata means.
- How to process millions of geographic points within memory and runtime limits.
- How spatial indexes accelerate queries and what their limitations are.
- How 3D rendering performance is measured and improved.
- How the asynchronous processing pipeline handles progress, errors, and reproducibility.
- How the AI agent executes geographic queries safely.

Prefer understanding and validating a small, complete vertical slice over adding technologies without a concrete need.
