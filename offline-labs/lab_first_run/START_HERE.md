# Lab - Your First Run: Ask Where an Order Is

Open **`notebook.ipynb`** and run it from top to bottom: click a cell, then press play (or Shift+Enter).

This is the first lab of the course, and it has no blanks. The code is the code from the video, already written, so there
is no `solution.ipynb` here. In the last cell you change the question yourself.

## What you need to know

This lab runs **offline**. It needs no API key, because `demostore_lab.py` stands in for Claude: a *simulator* that
computes each reply by rules from what you send. It is not a language model, so its words differ a little from the video.
At home you can set `ANTHROPIC_API_KEY` and `pip install anthropic`, and the same cells call Claude for real.

| File | What it is |
| --- | --- |
| `notebook.ipynb` | Your working file |
| `helpers.py` | Loads the test data and prints each step, as in the video |
| `demostore_lab.py` | The simulator |
| `data/` | 33 test orders and the carrier's news about parcels (on Udemy, cell 1 puts the files there) |

## If something goes wrong

- **`NameError`** - a cell above was skipped. Run the cells in order, from the top.
- **`No module named 'helpers'`** or **`'demostore_lab'`** - the notebook is alone, without the other files of this
  folder. Keep them together. In an online notebook, download the folder first: see the README one level up.
- **Nothing happens** - wait a moment: `[*]` next to a cell means that it is running.
