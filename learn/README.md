# DIA Learn

An offline course for reading and explaining the DIA codebase. Source pin: **2851a5c160bcefae82dc99acce0953d481f0d2f0**, the demo-kit head used to create dia-learn. This course does not modify engine behavior, deploy resources or open sealed grading answers.

Open [site/dia-learn.html](site/dia-learn.html), or the copy at `C:\Users\chait\Downloads\dia-learn.html`. It contains its own CSS, scripts and lessons. GitHub source links are optional external navigation; the page makes no external requests. The labs require the repository, not just the HTML file.

## Start here

From the repository root, using the existing environment:

```powershell
.local\llm-env\Scripts\python.exe -B learn/labs/run.py --list
.local\llm-env\Scripts\python.exe -B learn/labs/run.py 01_01
.local\llm-env\Scripts\python.exe -B learn/labs/05_02.py
.local\llm-env\Scripts\python.exe -B learn/labs/05_02.py --exercise
```

The recorded core loop is lab 05_02. It imports the real Resolver, Investigator, query compiler/consumer and evaluator, using an instructional response recording and in-memory external ports. The real grounded-answer validator binds the retained query citation and number; the saved result is a partial finding, not an invented source comparison. It is **not** a full historical cloud-worker replay. Module 10 separately replays retained portal/ServiceNow draft evidence through real delivery checks and repair protections. This distinction is printed by the lab and taught in the course.

## Safety and dependencies

Core labs block Python socket/network operations, filesystem writes and arbitrary subprocesses using an audit hook. They set bytecode writing off. Tests can intentionally provoke blocked operations; denied attempts do not mean those operations happened. One exact Node command is allowed for the saved-output renderer. That child blocks network, file writes and subprocess APIs before importing the real Teams and ServiceNow renderers. No credentials are loaded and no ticket is submitted.

The existing Python environment needs the repository's lineage/LLM/replay/workspace requirements; Node 24 is required for the renderer lab. Installing dependencies is setup, not an offline lab. CI performs setup first, then runs the guarded labs. The lab runner hashes pinned runtime sources and fails on drift; it will not silently teach changed production code. Use this branch or the same pinned source with the learn directory.

An audit hook protects these reviewed teaching helpers; it is not an OS sandbox for arbitrary malicious native code. Effective Azure access remains outside its proof. Do not treat it as permission to run unrelated operator scripts.

## Sources and verification

- [inventory.md](inventory.md): every tracked scripts/apps/infra file, grouped into teaching modules; uncertain or historical use is labelled.
- [boundaries.md](boundaries.md): tools, role hand-offs, controls and known failure boundaries, with pinned source links.
- [enforcement-sites.md](enforcement-sites.md): all explicit raise/assert sites under scripts/investigator; not a claim that every site is a security guard.
- [coverage.md](coverage.md): direct walkthrough coverage, with every remaining inventory file and its reason.
- [optional-labs.md](optional-labs.md): manual read-only Azure orientation and one optional owner-started live exercise.
- [report.md](report.md): measured runtimes, estimates, verification and remaining limitations.

Unit Markdown is the source rendered into the site. `course.py` and `teaching.py` hold the editorial structure; `build.py` resolves exact source spans and writes the unit Markdown and HTML. To make lasting editorial changes, change those source plans and rebuild. `data/lab-results.json` and `exercise-results.json` hold real captured outputs and measured timings; do not hand-edit them to make a test pass.

```powershell
.local\llm-env\Scripts\python.exe -B learn/build.py
.local\llm-env\Scripts\python.exe -B learn/test_learn.py
.local\llm-env\Scripts\python.exe -B learn/test_browser.py
```

The outer verification tools may write generated course files or screenshots and read Git. **The core lab processes cannot write files.** Screenshots are local at `.local/learn/screens/`. Tests validate exact excerpts and links against the pinned Git tree. HTTP availability of private GitHub links still depends on the reader's sign-in and is not claimed by an offline test.

Reading estimates use about 200 words/minute, an additional slower code allowance, measured lab time and two minutes per observation exercise. They are learning estimates, not promises about individual reading speed. Progress is stored locally, with an in-memory fallback when storage is unavailable.
