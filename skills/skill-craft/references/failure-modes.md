---
name: failure-modes
description: "Diagnose why a skill exists but never fires: six failure modes and their fix."
license: MIT
metadata:
  author: stx
---

# How a skill fails

Six ways a skill stops working, each with the mechanism and the check that catches it. The rule
that prevents each mode is written once, in `SKILL.md`; this file names the mechanism, so you can
recognize it in the wild.

## 1. It never loads

**Mechanism.** The trigger line names the topic, not the moment. The loader matches on what the user
says, so a skill described as "maintenance" never fires on "make it configurable".

**Check.** Read the trigger line alone. Can a stranger decide whether it applies to a task they are
holding? If not, it is a topic, not a trigger.

## 2. It loads and is not read

**Mechanism.** Length. The reader takes the top of the file, the tables, and the bold, then acts. A
rule below the first screen is not read; it is scrolled past while the failure happens.

**Check.** Cover the file below the first screen. Does what remains name the action for the task at
hand? If the answer is "keep reading", the structure is wrong.

## 3. It is followed and contradicts itself

**Mechanism.** The same claim written in two places. One copy gets edited, the other stays, and the
skill now asserts both versions. The reader follows whichever they hit first.

**Check.** Search a distinctive phrase from the rule across the skill. One hit is correct. Two is a
bug that will drift.

## 4. It states a value, not a decision

**Mechanism.** "Be careful", "keep it clean", "prefer simple code". These describe a mood. An agent
under pressure can satisfy them while doing the thing the skill meant to forbid.

**Check.** Try to violate the rule while claiming to follow it. If that sentence makes sense, the
rule is not falsifiable yet.

## 5. It documents instead of changing behavior

**Mechanism.** The skill explains the architecture, lists the files, and summarizes the design. All
true, none of it changes what the agent does next. The load cost is paid and no decision moves.

**Check.** For each section, name the decision it changes. A section that changes none is a document,
and documents belong where the work is, not in the skill.

## 6. It is skipped on purpose

**Mechanism.** The rule is read, understood, and bypassed by a rationalization the skill does not
answer: "this case is different", "the check passed so it is fine", "I'll verify after".

**Check.** Every rule that can be skipped has a red-flag row, and the thought is written in the
agent's own voice, not a polite version of it. If the table is empty, the author has not watched the
skill get used.

## What the modes have in common

Each one is invisible from inside the file. The skill reads well, the rules are true, and the
behavior does not change. That is why verification counts the failure in later sessions instead of
re-reading the file.

## Verification

- For the skill under review, name which of the six modes it currently shows, or state that none apply.
- Each named mode is answered by one specific change: a rewritten trigger, a split, a merged
  duplicate, a rule given a check, a deleted section, or a new red-flag row.
- The change is confirmed by behavior, not by re-reading: the failure is reproduced before the
  change and is absent after it.
