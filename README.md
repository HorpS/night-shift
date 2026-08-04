# Night Shift Sleep Scheduler

A dependency-free terminal program that makes a fair sleep/online schedule for
2–5 people.

Rules:

- 2–3 people: exactly 1 person is always online.
- 4–5 people: exactly 2 people are always online.
- Everyone has exactly the same total online and sleep time.
- Rotations favor long sleep blocks.
- Every shift ends at 10:30.
- A start time later than 10:30 is treated as the previous evening.

## Run it immediately

Python 3.9 or newer is recommended.

```bash
cd shift-sleep-scheduler
./night-shift
```

Then answer the two prompts.

You can also run it without prompts:

```bash
./night-shift -p 4 -s 00:30
```

The resulting plain-text schedule can be selected and copied directly from the
terminal.

## Install it as a global command

From inside the downloaded repository, run:

```bash
python3 -m pip install --user .
```

You can then use the command from any directory:

```bash
night-shift
night-shift -p 4 -s 22:30
```

If `pipx` is installed, this is an even cleaner isolated installation:

```bash
pipx install .
```

## Run the tests

```bash
python3 -m unittest -v
```
