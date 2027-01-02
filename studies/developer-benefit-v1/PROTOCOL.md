# Developer benefit pilot · Version 1

## Question and scope

Does showing the shipped CodeImpact queue and dependency paths alongside
a Python diff improve testing decisions and shorten review? Measure time
from revealing a prepared change to recording a decision. Exclude reading
instructions, breaks between tasks and report generation. This does not
measure full dashboard interaction, CI duration or net engineering hours.

## Before recruitment

Use eight consenting developers who can read Python tests and have not
seen the materials, key or preview. One session per person. Assign the
next unused slot P01 through P08 in arrival order. Do not select slots
based on experience, speed or prior outcomes. No substitutions after a
task is revealed. Record withdrawals as missing assignments. Do not
collect identifiers, demographics, screen recordings or keystrokes.

Use the same quiet desktop setup, browser and zoom throughout. Explain
the voluntary local workflow before any task. No outside help, hints,
execution, searches or diagnostic feedback. Each participant may stop
without returning any answers. Only a deliberate final download creates
a response file. A participant may decline to share it or request removal
using the slot before aggregation. Keep the files locally in an ignored
directory, accessible only to the facilitator. Delete individual responses
after checking the aggregate, within 30 days of collection. Never publish
individual files or participant quotes.

Each person sees four distinct, authored changes. Task orders follow
a four-row Williams design. Pair each order with source / assisted /
assisted / source and its inverse. Each task occurs once per position per
condition. Both views show the same change, full relevant sources, neutral
question and choices. Assisted views also show the actual ranked test IDs,
revision and edge types of validated recommendation paths, or an empty
queue. The arm is visible. Answer keys stay outside the participant pages.
Freeze the generated manifest before starting. Score only one version.
The study ID binds the client, scorer, plan, assignment table, keys and
rendered source and recommendations. It cannot authenticate a person.

## Measurements

Assume each example is self-contained, standard pytest fixtures are
available, and tests run individually. For each task, identify the one
assertion that changes from passing to failing, or that none do. Rate
confidence and decide whether this review alone justifies skipping the
rest of a project's required suite. Only the displayed tests are under
review. The required suite may have additional tests.

Each clock starts when the task appears. Record milliseconds using the
greater of elapsed wall and monotonic clocks, capped at 180 seconds.
Keep a pass or deadline in its assigned condition as unsuccessful, with
no imputed answer. Log a focus or visibility interruption without pausing.
Include interrupted trials in the primary comparison. Separately report
results for people without interruptions and by first condition. Retain
all complete sessions, regardless of speed, accuracy or disagreement.

- Correct means a match to the authored key. Safe and correct also
  requires keeping the required suite. Count unsafe skip decisions and
  high-confidence wrong answers separately. Neither is an inferred test
  failure in another project.
- For each person, compare the two arms' numbers correct and safe-correct
  (assisted minus source, each out of two). Compare mean elapsed time per
  task (source minus assisted). Repeat with 180 seconds charged to every
  unsuccessful or unsafe decision. The penalty is a scoring convention.
  Report the raw times separately.
- Report medians of the eight paired changes and positive, tied and
  negative counts. Show totals by condition and task. Missing assignments
  keep the study incomplete. With zero observations report no estimates.
- A favorable pilot signal requires a positive median safe-correct gain,
  more safe-correct decisions overall and no fewer correct picks. Require
  positive median time saved both raw and penalized, and no increase in
  either unsafe skip decisions or confident mistakes. Show each condition
  separately even if the joint rule fails. An incomplete cohort receives
  no verdict. No significance, general population, adoption or release
  claim follows from this small purposive pilot.

The separate, retrospective ranking analysis uses Milestone 6 source
judgments. Never mix its observations, automated timing or rehearsals
with developer records. Human outcomes require returned sessions and
facilitator confirmation.
