# Goal 0 · Set up the lab kit

**5–10 minutes**

Get the kit onto your computer and verify that Python can run the fixture checker.

## Prerequisites

- Python 3.10 or later
- A terminal and text editor
- Git for the clone option

Commands use `python3`. If your Python interpreter is named `python` or you use the Windows launcher `py -3`, substitute that command throughout the workshop.

## Get the files

Clone the repository and enter the new folder.

```bash
git clone https://github.com/otey247/agentic-architecture-labs.git
cd agentic-architecture-labs
```

You can also download and extract the ZIP. Open a terminal in the extracted folder that contains `lab.py`. [Download the workshop ZIP](https://github.com/otey247/agentic-architecture-labs/archive/refs/heads/main.zip)

## Check your setup

From the folder containing `lab.py`, run these commands.

```bash
python3 --version
python3 lab.py list
python3 lab.py check 01 --reference
```

The last command runs the supplied Lab 01 implementation to confirm the checker works. When you work on the lab, omit `--reference` to check your starter.

## Success criteria

- The version command reports Python 3.10 or newer.
- The lab list includes labs 01 through 22.
- The reference smoke test ends with this summary.

```text
7/7 fixtures passed
```

If Python cannot open `lab.py`, check that your terminal is open in the extracted or cloned folder that contains that file.

[Begin the guided workshop](workshop/index.md)
