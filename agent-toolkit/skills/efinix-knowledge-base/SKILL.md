---
name: efinix-knowledge-base
description: "Confirmed solutions for Efinity, the Efinity RISC-V IDE, Sapphire SoCs and Efinix boards: errors looked up by their exact text, and how-to questions looked up by topic. Use first whenever an Efinix tool prints an error or behaves unexpectedly, or a user asks how to do something with an Efinix tool, IP or board, before working it out from scratch."
---

# efinix-knowledge-base

Curated, confirmed answers: errors with a known cause and solution, and how-to questions with a known answer. Look a problem or question up here before investigating it. If an entry matches, use it and say which entry you used.

## Where the entries are
One file per area under `agent-toolkit/skills/efinix-knowledge-base/references/`:

| File | Area | Covers |
|---|---|---|
| `tool.md` | `TOOL` | Installing Efinity and the RISC-V IDE, environment, Python, Java, licences |
| `soc.md` | `SOC` | Sapphire SoC generation, IP Manager, `settings.json`, BSP |
| `build.md` | `BUILD` | Synthesis, place and route, bitstream, firmware `make` |
| `flash.md` | `FLASH` | Combined image, SPI Active and JTAG Bridge programming, boot check |
| `board.md` | `BOARD` | Development kits, USB / FTDI, serial ports, drivers |
| `debug.md` | `DEBUG` | JTAG, OpenOCD, GDB, Debugger cores, SoC port wiring |

New areas get their own file as entries arrive (for example `ddr.md`, `mipi.md`, `transceiver.md`, `ip.md`, `timing.md`).

## How to look up an entry
1. **Error:** take the exact error line the tool printed (the first error, not the last line of the log). **Question:** take its key terms (IP or feature name, device, tool step).
2. Search all area files at once for a distinctive part of it: a message code, a quoted phrase, a file, IP or feature name. Leave out paths, numbers and names that differ per project. Example: `grep -rn -i "JTAG Bridge version" agent-toolkit/skills/efinix-knowledge-base/references/`. Read only the matching entry, not whole files.
3. No hit? Open the one area file for the step or topic (table above) and scan its `###` titles.
4. Check that the entry fits: the **Applies to** versions and devices must cover this project (Efinity version from efinity-doctor, device from `agent-toolkit/tools/project.py`).
5. If it fits, use the **Solution** or **Answer** and report: `Knowledge base <ID>: <title>; applied <what>`.
6. If an error entry has a **Fixed in** version and the user is on that version or newer, the entry does not apply: debug normally.
7. If nothing matches, go to the topic's own skill (efinity-messages for `EFX-xxxx` codes, efinity-build, efinity-flash, efinix-boot-debug, the IP and board skills). Do not use an entry that only looks similar.

## Entry format
IDs are `KB-<area>-<nnn>`, then a short title. Keep each field to a line or two. There are two kinds of entry.

**Error entry**: a message or behaviour with a known cause.

| Field | Content |
|---|---|
| Symptom | The error text verbatim, in a code span, or the observed behaviour |
| Applies to | Efinity / RISC-V IDE versions, device family or device, OS if relevant |
| Cause | One line |
| Solution | Concrete steps or a command |
| Fixed in | Release that removes the issue, `open`, or `n/a` when it is expected behaviour |
| Verified | Where and when the solution was confirmed (board or tool run, date) |
| Source | User guide page, application note, or forum thread (see below) |

**How-to entry**: a question with a confirmed answer.

| Field | Content |
|---|---|
| Question | The question as users ask it, in one line |
| Applies to | As above |
| Answer | Steps, settings or a command |
| Watch out | Common mistakes or limits, if any |
| Verified | As above |
| Source | As above |

**Forum sources** name the thread and when it was last checked: `Efinix forum t/<id> (<url>), checked YYYY-MM-DD`. Signed-in Efinix forum users can open the link. The thread ID lets a later forum sync skip threads that are already covered and recheck answers that changed.

---

## Adding or changing an entry
- Add the entry to its area file under `references/`, at the end, with the file's next free number; then raise that number in the file's header line. A new area needs a new file and a row in the table above.
- One entry per root cause or per question. If two symptoms share a cause, list both under **Symptom**; if a question comes in several phrasings, put the most common one under **Question** and the others after it.
- Only add an entry once its solution or answer has been confirmed on a tool run, a board, or by an Efinix engineer, and fill in **Verified**.
- If the answer corrects or extends guidance in an existing skill (an IP, board or tool skill), change that skill instead of adding an entry, so the agent never sees two answers that disagree.
- Describe behaviour neutrally and factually ("the merger prints X; the output file is valid"), not as blame.
- When a release fixes an issue, set **Fixed in**; remove the entry once no supported Efinity version is affected.
- Keep IDs stable: never reuse the ID of a removed entry.
- Error-code meanings that come from the user guide (`EFX-xxxx`) belong in efinity-messages, not here.

### From the Efinix forum
- Take only threads whose answer is marked as the solution or confirmed by Efinix staff.
- Write the entry in your own words. Do not paste posts. Leave out customer names, company names, customer design details and unreleased product information. The forum link in **Source** credits the thread.
- One forum thread can give several entries, and several threads can confirm one entry; list every thread under **Source**.
- An entry that describes a defect in an Efinix product (tool, IP, silicon or board) needs approval from that product's owner before it is added to the public copy of this toolkit.

## Rules
- Never apply a solution whose **Applies to** does not cover the project's versions and device.
- Never suppress an error or change timing constraints because an entry looks similar.
- Always tell the user which entry you used.

## Related
efinity-messages (EFX message codes), efinity-doctor, efinity-build, efinity-flash, efinix-boot-debug, efinix-uart.

## Source
Entries record their own sources. Process: toolkit practice (not from an Efinix user guide).
