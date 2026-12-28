# Data Seeker

**[Open the library](https://mesoohonie.github.io/data-seeker/)** · **[Try the memory lab](https://mesoohonie.github.io/data-seeker/#lab)** · **[Explore neural caching](https://mesoohonie.github.io/data-seeker/#cache)** · **[Hardware atlas](https://mesoohonie.github.io/data-seeker/#hardware)** · [Download desktop ZIP](https://github.com/MeSooHonie/data-seeker/releases/download/v1.2.0/Data-Seeker-1.2.0.zip) · [Math and experiments](SCIENCE.md)

**Jordan Holmes** · Local research and model memory experiments · [Noncommercial license](LICENSE)

Tell Data Seeker **“Use 500 GB to study local AI memory and expert routing.”** Point it at a folder on your computer or a mounted NAS. It finds matching text, builds a bounded local library and assembles an evidence packet with filenames and line numbers. An optional local model can draft an answer. The index grows only as needed.

[![Memory lab. A 300 billion parameter dense model at four bits has a 150 GB raw weight footprint. With 112 GB available for weights, 38 GB are outside RAM.](capacity.svg)](https://mesoohonie.github.io/data-seeker/#lab)

## New in 1.2 · From wall to weights

[Explore 49 configuration profiles](https://mesoohonie.github.io/data-seeker/#hardware) including GB10, RTX Spark N1X, Ryzen AI Max and Apple silicon. Pick a specific system, check its adapter and cord evidence, then use its memory and Ethernet limits in the lab. A meter-log calculator estimates energy from time-stamped readings. Entries cover variants and regional SKUs. [See the comparison and primary sources](HARDWARE.md).

```sh
python hardware.py --list
python hardware.py --system spark-fe
python memory_plan.py --system asus-gx10-128
```

Ratings, sample observations and hypothetical loads have separate labels. Check the exact power assembly and the applicable manufacturer manual. The tool does not certify wiring or establish a safe circuit load.

## Try it in a minute

- **Library** starts with short original notes. Inspect the cited excerpts and the generated prompt. Paste that prompt into a model you trust, or save the evidence as JSON. Use your own approved text files in the browser preview, up to 50 files and 5 MB total. The preview uses tab memory and caps matching text bytes. Reloading resets it.
- **Memory lab** starts at 300 billion parameters, four bits and 128 GB. Try 1B, 70B and 1T, change the link speed, then replay the actual routes of a tiny sparse layer. Change the cache size from one to two. On this synthetic trace the file loads fall from 41 to 9.
- **Neural cache** compares a trained 81-parameter network, two simple rules and an offline optimum. Move the RAM slider to see how an allocation planner divides memory across eight layers. Export a real decision from the synthetic layer as a binary or spin problem for a future solver.
- **Dictate** requests on-device English recognition only if the browser supports it and has the language resources. It does not request a cloud fallback or install a language pack. Type or use a keyboard dictation service of your choice if necessary. Always review the transcription. The preview accepts simple phrases such as “Use five hundred gigabytes to study ocean currents.” The Python parser handles additional wording.

The document librarian and the expert experiment address different problems. Retrieval gives a model selected text. The experiment loads compatible numerical weights chosen by a router. Neither turns a dense 300B model into a 1B model. The lab shows why total parameters, active computation and network traffic can differ.

## Desktop

Use Python 3.11 or later with SQLite FTS5. No pip packages, model download, subscription or API key are required. Extract the ZIP to a local folder outside your source folder. On Windows double-click **Start-Data-Seeker.cmd**. On other systems, open a terminal in the project and run `python3 seeker.py studio`. Select a dedicated folder of approved documents. Windows users can also use `py -3` for the commands below.

The [desktop release](https://github.com/MeSooHonie/data-seeker/releases/latest) includes a starter folder named `notes` with eight example files. Choose that folder for a first run.

The private studio runs on a random loopback port. Stop it with Ctrl+C. If a folder picker is unavailable, supply `--source` and the path yourself. Each source folder gets its own local database under `DataSeeker` in the local application data directory or `~/.local/share`. The terminal prints its location. You can choose an explicit path with `--db`.

### First project

Create a folder named `notes` beside the scripts with a UTF-8 file named `routing.txt`. Give it a few lines on a topic, for example “A sparse router selects two experts. The expert cache retains recent weights.” Then run the following commands in the project directory. The plan command parses your words without reading your drives.

```sh
python seeker.py plan "Allocate five hundred gigabytes to study model memory"
python seeker.py build "Use 500 GB to study expert routing" --source notes --db lab.sqlite3
python seeker.py ask "What does the expert cache retain?" --db lab.sqlite3
python seeker.py info --db lab.sqlite3
python seeker.py studio --source notes --db lab.sqlite3
```

A mounted share can replace `notes`. For example, use `--source "Z:\Reference"` on Windows. Keep databases on the local computer. Run build again after source changes. A successful refresh replaces the previous selection for that index, removes stale results and reuses unchanged passages. Use separate database files to keep multiple topics. CLI search uses the saved copy even when the source is disconnected.

### Take a longer pass

```sh
python study.py "Compare expert routing and weight caching" --db lab.sqlite3 --state investigation.sqlite3 --hours 24 --steps 24 --patient
```

The research runner separates subtopics, tries common English inflections, follows related terms up to two hops, keeps each branch tied to the question, checkpoints completed searches and assembles evidence by topic. It stops early when useful work runs out. A time budget is checked between units of work. It does not schedule a background task, train a model or force the computer to work for 24 hours.

Rerun the same command to resume a deadline or interruption. Increase the cumulative step limit up to 128 to go further. A changed source snapshot, question or model requires a new state file. At most 32 local searches per rolling minute are allowed per job. With `--patient` the runner waits and resumes automatically at that limit, within the same deadline. Otherwise wait for the reported interval before resuming. State includes private questions and excerpts. Keep it local and allow up to 16 MiB plus a temporary journal in addition to the main index.

### Optional research discovery

```sh
python seeker.py discover "Use 10 MB to study ocean currents" --out oceans --count 5 --allow-wikipedia
python seeker.py ask "What influences currents?" --db oceans/library.sqlite3
```

Only this explicit discovery command sends a topic to English Wikipedia. Use a public topic. It requests up to ten article introductions once using the [MediaWiki API](https://www.mediawiki.org/wiki/Extension:TextExtracts). It stores attribution, source URLs and the text in a new collection. Check the original article, its references and [reuse terms](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content). Wikipedia text has its own license. Treat these introductions as leads. Service availability, rate limits and network permissions apply. A failed disk write can leave partial source files in the new directory. Inspect those before retrying with another name.

### Optional local answers

With a trusted, running [Ollama](https://docs.ollama.com/faq) server, disable cloud features on the server using `OLLAMA_NO_CLOUD=1`. Choose a local GGUF model already installed, replace `MODEL_NAME` below and review what will be shared with that process. Use both flags to opt in. The same two flags work with `study.py`.

```sh
python seeker.py ask "What does the expert cache retain?" --db lab.sqlite3 --model MODEL_NAME --allow-local-model
```

The adapter checks local metadata and calls only 127.0.0.1 port 11434. It does not download weights. You control that server and its network access. Treat source documents as untrusted and verify the model's citations. Prompt instructions do not guarantee protection from misleading content. No tool commands are executed from an answer.

## Measure before buying hardware

```sh
python inventory.py "/path/to/model.safetensors" --ram-gb 128 --reserve-gb 16
python seeker.py lab --slots 2
python expert_lab.py --compare --cache-slots 2
python benchmark.py
```

- **Inventory** reads [SafeTensors](https://github.com/safetensors/safetensors#format) headers and, where available, a shard map. Use one file or a directory with one compatible shard family. It reports tensor payload bytes, a nonresident lower bound and recognized layer and expert names. Stored elements can include packed data and scales. This does not validate the tensor values, run inference, inspect GGUF or estimate every runtime allocation.
- **Expert lab** generates eight small binary experts and compares paged outputs with an all-resident reference. To exercise a mounted drive, add `--directory` and a trusted writable test path. The lab creates and removes its own temporary expert files. File reads are logical counts, which can differ from physical NAS traffic.
- **Benchmark** generates temporary test documents, checks 100 marker lookups and reports actual timings on your machine. See [SCIENCE.md](SCIENCE.md) for formulas, assumptions and counterexamples.

## New in 1.1 · Which experts stay in RAM?

On one simulated 128 GB system the planner reduced held-out misses from **430 to 289** versus a balanced split. On 24 changing-focus traces, the small network beat recent-use eviction 23 times. On 24 return-and-scan traces it lost to frequency every time. These are separate experiments on synthetic requests. The [math and limitations](SCIENCE.md#7-learn-which-experts-to-keep) explain how to reproduce them.

| Try it | What you get |
| --- | --- |
| `python memory_plan.py` | Exact layer allocation for the calibration trace and a separate test against a balanced baseline. Supply [your own route IDs](SCIENCE.md#8-split-128-gb-across-layers) with `--trace routes.json`. |
| `python learning_lab.py --all-slots` | Train a reuse predictor and compare three file-backed policies with a future-aware lower bound. |
| `python replication.py` | Repeat 96 paired runs and estimate uncertainty from whole-trace resampling. Compare with [the raw data](replication.json). |
| `python learning_lab.py --exchange` | Export a four-slot eviction decision for a [future solver](SCIENCE.md#9-a-solver-interface-for-future-hardware). Includes QUBO, Ising and the classical answer. |

All four commands run locally with the Python standard library. The solver interface has no quantum provider, billing integration or remote execution. The reference CPU solver checks every candidate solution returned by an adapter.

## Scope and privacy

Desktop indexing reads UTF-8 .txt, .md and .rst files up to 8 MiB each. It skips links, hidden entries, some sensitive filenames and unsupported files. Choose a dedicated source folder. Filename filters cannot detect every secret. Search is lexical, so synonyms and unfamiliar wording can miss relevant material. Topic filtering keeps whole documents containing any retained topic word. Use `--all` with build to include every eligible document.

The budget limits the persistent SQLite file, with page rounding and a free-space check. Discovery also subtracts the saved source text from its budget. Existing source files, study state, temporary journals, exports and model weights are separate. An over-budget refresh rolls back. Select a narrower topic or a fresh index near the cap. The local index stores **unencrypted copies**. Use appropriate disk protections. Do not publish the index, private prompts or customer data.

## Verify the implementation

```sh
python -B -m unittest discover
node --test engine.test.cjs
```

Python tests include real temporary files, SQLite rollbacks and loopback studio requests. Public API and Ollama responses are simulated. Browser math and ranking checks use Node.js 22+. Neither a production NAS nor a full 300B model is required to reproduce the synthetic experiments.

## Commercial permission

**Written permission from Jordan Holmes is required before commercial use.** Read the [Data Seeker Noncommercial License](LICENSE). You can study, adapt and share covered material for noncommercial purposes under those terms.

[Contact Jordan privately on LinkedIn](https://www.linkedin.com/in/jordan-holmes-057848104/) or [request a licensing conversation on GitHub](https://github.com/MeSooHonie/data-seeker/issues/new?title=Commercial%20permission%20request). GitHub issues are public. Share only a general description there. A request by itself grants no rights.

Project by **Jordan Holmes** · [Holmes Web](https://holmesweb.ca) · Built with ChatGPT assistance for design, implementation and testing.
