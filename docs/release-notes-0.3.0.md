# v0.3.0 — installer transactions and a gate that can see a bad release

A failed install can no longer lose a skill name, and the gate now checks the two things that were
only ever checked by hand: that a link lands on a real heading, and that a release tag matches
`VERSION`.

## Installers

- **A failed swap no longer loses the skill name.** The old link is parked beside the destination
  and renamed back when the replacement fails, instead of being deleted first.
- **A dangling link is restored as a dangling link.** Uninstall used to skip a previous target that
  no longer existed, dropping a link the user still had. Windows junctions cannot point at a missing
  target, so `install.ps1` says so and removes the link instead of pretending.
- **No `mv -T`.** GNU-only; macOS fell back to delete-then-rename. Parking the old name makes the
  destination absent, so the swap is a plain rename everywhere.
- **A backed-up directory comes back when linking fails.** The message used to claim "previous state
  kept" while the directory sat under `_backup_*` and the name was empty.
- **A stale staging name that is not a link is refused.** `ln -s` into a leftover real directory
  creates the link inside it, and the following `mv` would move that directory onto the skill name.
- **An interrupted run recovers** before the next run decides anything.

## Quality gate

- **Anchor validation** — a `#fragment` must match a heading in the target file, bare same-file
  anchors included.
- **Tag validation** — on a tag push, `VERSION` must equal the tag, read from `GITHUB_REF`.
- Gate tests 27 → 32.

## CI

- The bash installer runs on macOS too, with a portable `resolve()` instead of `readlink -f`.
- Failure injection for a blocked swap and a blocked link creation, dangling-link restore, and
  recovery of an interrupted run, on both installers.
- This release is published by `.github/workflows/release.yml`, which packages the four skills and
  attaches `SHA256SUMS` — verify with `sha256sum -c SHA256SUMS`.

## Verify

```
sha256sum -c SHA256SUMS
tar -tzf craft-skills-0.3.0.tar.gz | grep SKILL.md
```

All five CI jobs (gate and installer on Ubuntu, Windows and macOS) are green on this tag.
