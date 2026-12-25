# GearShift: the two-way gearbox engine: presentation plan (LG-7)

This is the order of your slides, with what to put on each one. Make the slides in PowerPoint or Google Slides, one slide for each heading below, in the same order.

- The first 4 slides are about the whole project. The team lead presents them, or anyone the team chooses.
- Then each member presents their own part: one slide for each of their tickets, then one slide on what their part achieved. The team lead goes first.
- The last slides are the live demo and the conclusion.
- Keep each slide short: a heading, 3 to 5 points, and one number or picture. Say the rest out loud.
- If a ticket was not finished, say so plainly and say what it was meant to do. That is fine; never present work that was not done.

## Order of speakers

1. **Bezawada Satya Rugved**: team lead, part 1 (`gearshift/gearboxes.py`)
2. **B Ravi Teja**: part 2 (`gearshift/reciprocal.py`)
3. **Agolu Sai Charan**: part 3 (`gearshift/substitution.py`)
4. **Kyama Ramacharan Teja**: part 4 (`gearshift/transforms.py`)
5. **Gangula Vignesh**: part 5 (`gearshift/verify.py`)

## Opening slides (whole project)

### Slide 1: Title

- Project: **GearShift: the two-way gearbox engine**
- Client: GearShift Conveyors Pvt. Ltd. (contact: Imran Sheikh, Chief Engineer)
- Team: LG-7. Members: Bezawada Satya Rugved (lead), B Ravi Teja, Agolu Sai Charan, Kyama Ramacharan Teja, Gangula Vignesh
- Your college, course and the date

### Slide 2: Objective

- The problem: Founded in 2009 by two fitters who repaired mill machinery. GearShift Conveyors builds conveyor belts and gearboxes for rice mills around Raichur. Mills load and unload on the same belt, so a belt must run both ways at matching speeds; some catalogue gearboxes cannot, and engineers work out each new gearbox's speeds by hand. GearShift is fictional.
- In one line: A conveyor maker whose belts must run both ways, and whose catalogue cannot say which gearboxes can.
- What each sprint delivered: Sprint 1, Speeds as roots; Sprint 2, Every gearbox in the catalogue; Sprint 3, Design the two-way gearbox
- Say what a good result looks like for the client

### Slide 3: Case study and literature survey

- The case: GearShift Conveyors Pvt. Ltd. and why the problem matters to it (see slide 2)
- The mathematics used: Linear Algebra Essentials: Modules 8 and 9 (Theory of Equations: formation and transformation, reciprocal equations)
- For each topic: what it is in one line, and which part of the project uses it
- Cite your course modules and one or two textbooks on the topic

### Slide 4: How the system fits together

- One picture: the client's data files go in, each part does its job, the answers come out
- Part 1: `gearshift/gearboxes.py`, gearbox data (lead) (Bezawada Satya Rugved)
- Part 2: `gearshift/reciprocal.py`, recognising reciprocal equations (B Ravi Teja)
- Part 3: `gearshift/substitution.py`, the substitution method (Agolu Sai Charan)
- Part 4: `gearshift/transforms.py`, transformations (Kyama Ramacharan Teja)
- Part 5: `gearshift/verify.py`, verification (Gangula Vignesh)
- Tools: Python and NumPy

## Member slides

## Bezawada Satya Rugved (team lead): 6 slides

### Slide 5: GS-1, A gearbox's equation from its gear ratios

- Goal: Imran's engineers think in gear ratios. Everything we build works on one thing: the gearbox's equation. This ticket makes it, so it comes first.
- Where: `gearshift/gearboxes.py`, the section marked `GS-1`
- Show: the demo steps "The gear ratios back from each practice gearbox's equation" and "Belt speed of each gear of the first gearbox in the catalogue (m/min, fastest first)"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 6: GS-6, Check all 40 gearboxes in the catalogue

- Goal: GS-1 handled one gearbox. Now the whole catalogue.
- Where: `gearshift/gearboxes.py`, the section marked `GS-6`
- Show: the demo step "Gearboxes in the catalogue that are NOT two-way"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 7: GS-11, Imran's request: every speed a mill asks for

- Goal: The client asked: "The mills like what they have seen. They now ask for one more thing: please make our belts run at any speed a mill asks for, using the gearboxes we already have.
- Where: `writeups/GS-11.md` (your written answer)
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 8: GS-12, The gearbox designer

- Goal: This is the third thing Imran asked for: from the forward speeds a mill wants, design a gearbox that runs both ways.
- Where: `gearshift/gearboxes.py`, the section marked `GS-12`
- Show: the demo step "A two-way design for the first mill's request: ratios and its equation"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 9: GS-17, The final report for Imran

- Goal: At the end of the project Imran shows this report to GearShift's owners and to the mills.
- Where: `writeups/GS-17.md` (your written answer)
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 10: What Bezawada Satya Rugved's part achieved

- Part 1: `gearshift/gearboxes.py`, gearbox data (lead)
- How the tickets above add up: GS-1 → GS-6 → GS-11 → GS-12 → GS-17
- Run your part live: `python demo.py gearboxes` (or double-click the run file, press N and type `gearboxes`)
- What it means for the client, in one sentence, with one number

## B Ravi Teja: 4 slides

### Slide 11: GS-2, Is this equation reciprocal?

- Goal: A two-way gearbox has every forward gear r together with its reverse 1/r. Its equation then has a pattern you can see without solving it: the coefficients read the same forwards and backwards. That is a reciprocal equation.
- Where: `gearshift/reciprocal.py`, the section marked `GS-2`
- Show: the demo step "Kind of each test equation, first ones"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 12: GS-7, Odd degrees: divide out the root 1 or −1

- Goal: A gearbox with a direct gear (ratio 1) or a reverse direct gear (ratio −1) has an equation of odd degree, or an anti-symmetric one. Before solving, we take that gear out.
- Where: `gearshift/reciprocal.py`, the section marked `GS-7`
- Show: the demo step "Odd-degree equations with the unit root divided out"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 13: GS-13, Degree 6 by substitution

- Goal: Three forward gears and their reverses make an equation of degree 6. The substitution still works, and it gives a cubic.
- Where: `gearshift/reciprocal.py`, the section marked `GS-13`
- Show: the demo step "All six roots of each degree-6 equation"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 14: What B Ravi Teja's part achieved

- Part 2: `gearshift/reciprocal.py`, recognising reciprocal equations
- How the tickets above add up: GS-2 → GS-7 → GS-13
- Run your part live: `python demo.py reciprocal` (or double-click the run file, press N and type `reciprocal`)
- What it means for the client, in one sentence, with one number

## Agolu Sai Charan: 4 slides

### Slide 15: GS-3, A gear and its reverse from their sum

- Goal: The trick that solves every reciprocal equation starts here. If a gear r and its reverse 1/r add up to k, then x + 1/x = k. Multiply by x and it is a quadratic you already know how to solve.
- Where: `gearshift/substitution.py`, the section marked `GS-3`
- Show: the demo step "The gear and its reverse for each speed sum"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 16: GS-8, Degree 4 by substitution

- Goal: A gearbox with two forward gears and their reverses has an equation of degree 4. NumPy can solve it, but we want the method the engine is built on: substitution.
- Where: `gearshift/substitution.py`, the section marked `GS-8`
- Show: the demo step "All four roots of each degree-4 equation"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 17: GS-14, The solver: any reciprocal equation up to degree 6

- Goal: Now one function that solves any reciprocal equation the catalogue can hold, degree 2 to 6.
- Where: `gearshift/substitution.py`, the section marked `GS-14`
- Show: the demo step "Every test equation solved, checked against NumPy"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 18: What Agolu Sai Charan's part achieved

- Part 3: `gearshift/substitution.py`, the substitution method
- How the tickets above add up: GS-3 → GS-8 → GS-14
- Run your part live: `python demo.py substitution` (or double-click the run file, press N and type `substitution`)
- What it means for the client, in one sentence, with one number

## Kyama Ramacharan Teja: 4 slides

### Slide 19: GS-4, Turn a gearbox round: the reciprocal transformation

- Goal: When a belt runs the other way round, every gear ratio r becomes 1/r. We do not need to solve anything to get the new equation: reverse the list of coefficients.
- Where: `gearshift/transforms.py`, the section marked `GS-4`
- Show: the demo step "Each equation turned into the one whose roots are the reverses (1/r)"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 20: GS-9, Run it backwards, make it faster

- Goal: Two more changes Imran's team makes every week, and each is a simple change to the equation:
- Where: `gearshift/transforms.py`, the section marked `GS-9`
- Show: the demo step "Each equation with every gear made k times faster"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 21: GS-15, Gears nobody can build: roots that are not real

- Goal: Suppliers send us equations for gearboxes they could make. Some of those equations have roots that are not real: a gear like 1.5 + 0.8i cannot be cut from steel.
- Where: `gearshift/transforms.py`, the section marked `GS-15`
- Show: the demo step "Suppliers' proposed gearboxes that cannot be built (a gear that is not a real number)"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 22: What Kyama Ramacharan Teja's part achieved

- Part 4: `gearshift/transforms.py`, transformations
- How the tickets above add up: GS-4 → GS-9 → GS-15
- Run your part live: `python demo.py transforms` (or double-click the run file, press N and type `transforms`)
- What it means for the client, in one sentence, with one number

## Gangula Vignesh: 4 slides

### Slide 23: GS-5, Note for Imran: why a two-way belt needs every speed to come with its reverse

- Goal: Before we build anything, Imran wants to know what "two-way" means for his gearboxes, in his words.
- Where: `writeups/GS-5.md` (your written answer)
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 24: GS-10, Check a root: by putting it back, and on a graph

- Goal: An engineer once gave Imran a speed for a new gearbox that was simply wrong. From now on every root is checked before it leaves the team, in two ways:
- Where: `gearshift/verify.py`, the section marked `GS-10`
- Show: the demo step "How far each proposed root is from making its equation true"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 25: GS-16, The catalogue report: a gear for each mill request

- Goal: Mills ask Imran for belt speeds every week. Today nobody can say quickly which gearbox comes closest.
- Where: `gearshift/verify.py`, the section marked `GS-16`
- Show: the demo step "The two-way gearbox that meets each mill's request (None: no gear within 5%)"
- Status: finished and merged
- Say what you did, one difficulty, and how you checked the answer

### Slide 26: What Gangula Vignesh's part achieved

- Part 5: `gearshift/verify.py`, verification
- How the tickets above add up: GS-5 → GS-10 → GS-16
- Run your part live: `python demo.py verify` (or double-click the run file, press N and type `verify`)
- What it means for the client, in one sentence, with one number

## Closing slides

### Slide 27: Live demo

- Double-click the run file (see README.md, "Start here") or type `python demo.py`
- It runs every part on the client's data, in order, and prints each answer
- A part that is not finished prints "not written yet" and the demo carries on

### Slide 28: Results and limits

- Take the numbers and limits from your final report in `writeups/` (GS-17)
- What the client can now do that they could not before

### Slide 29: Conclusion and future work

- What you learned
- What you would build next, and what you would need from the client

### Slide 30: Thank you and questions

- LG-7: Bezawada Satya Rugved, B Ravi Teja, Agolu Sai Charan, Kyama Ramacharan Teja, Gangula Vignesh

## The parts and tickets

| File | Part | Written by | Tickets |
|---|---|---|---|
| `gearshift/gearboxes.py` | 1 | Bezawada Satya Rugved | GS-1 (merged), GS-6 (merged), GS-12 (merged) |
| `gearshift/reciprocal.py` | 2 | B Ravi Teja | GS-2 (merged), GS-7 (merged), GS-13 (merged) |
| `gearshift/substitution.py` | 3 | Agolu Sai Charan | GS-3 (merged), GS-8 (merged), GS-14 (merged) |
| `gearshift/transforms.py` | 4 | Kyama Ramacharan Teja | GS-4 (merged), GS-9 (merged), GS-15 (merged) |
| `gearshift/verify.py` | 5 | Gangula Vignesh | GS-10 (merged), GS-16 (merged) |
