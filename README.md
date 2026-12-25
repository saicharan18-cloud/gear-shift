# GearShift: the two-way gearbox engine (LG-7)

## Start here

This folder is your team's whole project: the code every member wrote, the client's data, your written answers, and what you need to present it.

### 1. Install Python (once)

You need Python 3.10 or newer. Get it from https://www.python.org/downloads/. On Windows, tick **"Add python.exe to PATH"** during setup.

### 2. Run the project

Pick the way you like. Each one installs NumPy by itself the first time.

- **Windows:** double-click `RUN_DEMO_WINDOWS.bat`. It runs the whole project by itself after 10 seconds (or press Y). To run one part, press N and type its name (gearboxes, reciprocal, substitution, transforms, verify).
- **Mac or Linux:** open a terminal in this folder and type `bash RUN_DEMO_MAC_LINUX.sh` (add a part name to run one part).
- **VS Code:** File > Open Folder, and choose this folder. Then press **F5** and pick "Run the whole project" (VS Code asks to install the Python extension the first time: say yes). Or use Terminal > Run Task.
- **Any terminal:**

```
pip install numpy pytest
python demo.py                 # the whole project on the client's data, part by part
python demo.py gearboxes      # one part only
python check_project.py        # which functions are written, then the tests
```

On Windows, type `py` instead of `python` if `python` is not found.

The demo never crashes: a part that is not finished prints "not written yet" and the demo carries on with the next part.

### 3. What is in this folder

| File or folder | What it is |
|---|---|
| `RUN_DEMO_WINDOWS.bat`, `RUN_DEMO_MAC_LINUX.sh` | One-click run files (step 2) |
| `demo.py` | Runs your code on the client's data and prints each answer, ticket by ticket |
| `check_project.py` | Lists which functions are written, then runs the tests |
| `gearshift/` | The code. One file per part; each file starts with who wrote it, and each ticket's code is marked with its ticket number |
| `data/` | The client's files the code reads. Do not change them |
| `tests/` | The team's own tests |
| `writeups/` | The written answers: client notes and the final report, one file per ticket |
| `PRESENTATION.md` | Your slide plan: every slide, in order, and who presents it |
| `.vscode/` | Settings that give VS Code its Run buttons (step 2) |

### 4. Presenting to the externals

1. Make your slides from `PRESENTATION.md`, in its order: 4 opening slides, then each member's slides (the team lead first), then the demo and the conclusion.
2. For the live demo, run the whole project (step 2). Each member can run just their own part, for example `python demo.py gearboxes`.
3. If asked about the code, open your file in `gearshift/` and find your ticket number: your code is in that section.
4. Your written answers are in `writeups/`, if you are asked about them.

---

## The code guide (what the team worked from)
# gearshift-two-way-gearbox

The delivery repo for GearShift's Two-Way Gearbox Engine. One team, one repo,
five parts.

## Layout

    gearshift/          the package the team writes
      gearboxes.py      part 1: gearbox data (lead)              GS-1, GS-6, GS-12
      reciprocal.py     part 2: recognising reciprocal equations GS-2, GS-7, GS-13
      substitution.py   part 3: the substitution method          GS-3, GS-8, GS-14
      transforms.py     part 4: transformations                  GS-4, GS-9, GS-15
      verify.py         part 5: verification                     GS-10, GS-16
      shared.py         helpers everyone uses. Do not edit
    data/               the client's files. READ-ONLY
    tests/              your own tests. Write them; they are not the mark
    probes/             the acceptance probes. Appear at review time

**Each part has its own file.** Work in your own file only. Five people
editing five files never overwrite each other.

Every function already has its name, a description, a worked example and
the steps. You write the body.

## The rules the whole team shares

They are in `gearshift/shared.py`.

1. **An equation is a list of coefficients, highest power first**, as
   `np.poly`, `np.roots`, `np.polyval` and `np.polydiv` use them:
   x² − 2.5x + 1 is `[1, -2.5, 1]`.
2. **Roots are listed with `shared.sorted_roots`**: largest real part first. A
   real root is a plain float; a root that is not real stays complex.
3. **A gear r and a gear s are a pair** when |r × s − 1| ≤ `shared.PAIR_TOL`.
   The gears 1 and −1 are their own pair.
4. **Two coefficients are equal** when they differ by at most
   `shared.COEF_TOL` times the largest coefficient.
5. **A belt speed is 60 metres a minute times the ratio** (`shared.BASE_SPEED`).
   A mill's request is met within 5% (`shared.MATCH_LIMIT`).

## The data

| file | what it is |
|---|---|
| `data/gearboxes.csv` | the catalogue: 40 gearboxes, their names and gear ratios (separated by `|`) |
| `data/mill_requests.csv` | this month's 25 mill requests: request, mill, belt speed in metres a minute |
| `data/two_way.json` | the catalogue gearboxes that are truly two-way |
| `data/practice_gearboxes.json` | six small gearboxes, as gear ratios |
| `data/sample_gearbox.json` | one gearbox with its belt speeds, for the note to Imran |
| `data/test_polynomials.json` | 20 equations to sort into symmetric, anti-symmetric or neither |
| `data/speed_sums.json` | sums k = x + 1/x |
| `data/transform_cases.json` | equations to turn round, run backwards and scale by k |
| `data/odd_equations.json` | reciprocal equations with the root 1 or −1 |
| `data/quartics.json` | degree-4 reciprocal equations |
| `data/root_checks.json` | equations, two proposed roots each, and a window for the graph |
| `data/design_requests.json` | the forward ratios eight mills want |
| `data/sextics.json` | degree-6 reciprocal equations |
| `data/test_equations.json` | 30 reciprocal equations of degree 2 to 6 |
| `data/proposed_equations.json` | suppliers' proposals, as equations |

## How the mark works, so nobody is surprised

An acceptance run does **not** run your tests. It calls the functions your
ticket names, with inputs from the files in `data/` and a few small made-up
cases, and compares what they return with a reference solution, outside your
code. Numbers may differ by about 0.0001.

- **The probe has no expected values.** You can read `probes/` to see exactly
  which calls are made. It will not tell you what number you should get.
- **A function that raises fails only the checks that need it.** The rest
  still run.
- **Only your own functions are called for your ticket**, with inputs that do
  not depend on a teammate's file.

## Running things

    python -m pytest tests/ -q             # your tests
    python probes/probe_gs_001.py          # a probe, as the check runs it

Only NumPy is installed. No scikit-learn, no pandas, no SciPy.
