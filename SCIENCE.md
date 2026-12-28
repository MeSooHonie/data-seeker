# Data Seeker · What a NAS can contribute to a local model

**Jordan Holmes** · [Data Seeker Noncommercial License 1.0](LICENSE)

Suppose a workstation can hold one model and a network drive can hold a much larger one. Which bytes must cross the network to answer a question? Data Seeker explores two distinct mechanisms. A librarian can select **documents** for an existing model. A compatible sparse network can select **weights** while it runs. The first mechanism works with ordinary text today. The second is a controlled experiment.

## 1. Give the librarian a budget

Try the following from the project directory. The first command only interprets the instruction. For the next two, use a folder named `notes` containing a UTF-8 file named `routing.txt` with the sentence “A router selects experts for each token.”

```sh
python seeker.py plan "Allocate five hundred gigabytes to study local models"
python seeker.py build "Use 8 MB to study experts" --source notes --db demo.sqlite3
python seeker.py ask "What selects experts for each token?" --db demo.sqlite3 --json
```

The first instruction means 500,000,000,000 bytes. The second caps the main local SQLite file at 8,000,000 bytes. [The indexer](library_index.py) rounds the effective ceiling down to whole database pages, also accounting for free space and rollback headroom. It allocates pages as needed. Leave additional space for the source files, temporary operations and journal. A failed refresh rolls back to the last committed snapshot.

Eligible documents matching any retained topic term contribute passages of at most 1,200 characters. Content hashes identify exact duplicates. Refreshes reread the files and reuse unchanged passage rows. A NAS can hold those sources. The local index contains copies of passage text, so protect it like the originals.

## 2. Choose evidence that adds information

The desktop search uses [SQLite FTS5](https://www.sqlite.org/fts5.html) and BM25. Rare matching terms carry more weight, repeated terms have diminishing returns and passage length influences the score. One file can dominate the first few hits with nearly identical paragraphs.

[The evidence selector](briefing.py) uses maximal marginal relevance to reduce that repetition. For candidate $d$ at one-based rank $r$ and selected set $S$, it maximizes

$$
M(d)=\frac{0.65}{\sqrt{r}} - 0.35 \max_{s\in S}
\frac{|W_d\cap W_s|}{|W_d\cup W_s|}
$$

Here $W$ contains distinct case-folded words. The overlap penalty starts at zero. A maximum overlap of 0.85 or more excludes a candidate. For example, rank two with 0.8 overlap scores about 0.180. Rank three with zero overlap scores about 0.375 and gets picked first.

The CLI reranks up to 24 hits and packs up to 12 excerpts into a 6,000-character default prompt, including the question, instructions and source locations. Model token counts depend on the tokenizer. The [browser preview](engine.js) uses its own in-memory BM25 implementation and up to eight excerpts. Rankings can differ.

This is a practical application of [retrieval-augmented generation](https://arxiv.org/abs/2005.11401) when paired with a local generator. The model’s trained parameters stay fixed. Missing terms can hide relevant sources. A citation gives you a way to check a claim.

## 3. Estimate the transfer floor

Use [DGX Spark hardware](https://docs.nvidia.com/dgx/dgx-spark/hardware.html) as a GB10 example. Model the advertised 128 GB as decimal units. Reserving 16 GB for the system, runtime and working data is an illustrative assumption. Actual requirements vary with context length, batch size and implementation.

| Quantity | Calculation | Result |
| --- | --- | --- |
| Ideal packed weights | $10^{12}\times4/8$ bytes | 500 GB |
| Illustrative weight capacity | $128-16$ GB | 112 GB |
| Missing weights | $500-112$ GB | 388 GB |
| Payload rate | $10\times0.80/8$ GB/s | 1 GB/s |
| One full missing-weight transfer | $388/1$ seconds | 388 s |

If every missing byte must arrive over that link once, the transfer alone takes at least **6 minutes 28 seconds** at that payload rate. Quantization scales, metadata, storage latency and additional transfers can increase the requirement. Cache reuse, batching and sparse execution change the bytes required per output. This calculation predicts neither generation speed nor model quality. A smaller model cannot generally substitute arbitrary blocks from a larger dense model.

## 4. Test sparse execution directly

[Mixtral](https://arxiv.org/abs/2401.04088) illustrates trained sparse routing. [The lab](expert_lab.py) uses a synthetic CPU layer with eight experts. For each of 32 input vectors, a geometric router selects two experts and normalizes their scores by softmax. The output is

$$
y=x+\sum_{i\in\mathrm{Top2}(x)}g_i W_{i,\mathrm{out}}\tanh(W_{i,\mathrm{in}}x).
$$

Each expert expands 12 components to 24 and projects back to 12. Its 576 binary32 weights occupy 2,304 bytes. The header and checksum add 16. The cache evicts the least recently used expert when full.

```sh
python seeker.py lab --slots 1
python seeker.py lab --slots 2
python seeker.py lab --slots 8
```

| Slots | Hits | Misses | Logical file bytes read |
| --- | --- | --- | --- |
| 1 | 23 | 41 | 95,120 |
| 2 | 55 | 9 | 20,880 |
| 8 | 56 | 8 | 18,560 |

With two slots, 55 of 64 requests hit the cache. The largest absolute difference across 384 output components against a separate resident implementation was approximately $2.22\times10^{-16}$, below the $10^{-12}$ tolerance. The browser replays [recorded routes](trace.js). Operating-system caching can change physical traffic. This test establishes numerical agreement for the synthetic inputs. Trained-model accuracy, NAS throughput and peak workstation memory require separate measurements.

## 5. The 300B target on 128 GB

With the same assumptions and 300 billion parameters, the raw weights total **150 GB**. The local weight budget is **112 GB**. The remaining **38 GB** would take at least 38 seconds for one full transfer at the assumed 1 GB/s. A 70B model at four bits has a 35 GB raw footprint. A 1B model at four bits has a 0.5 GB raw footprint. Actual files and resident memory differ. Run `python inventory.py PATH --ram-gb 128 --reserve-gb 16` on a local SafeTensors file or compatible directory to inspect stored bytes without loading the payload.

### Comparing transfer budgets

In the lab's hypothetical sparse design, 4% of weights are shared. The other 96% are split evenly into 64 experts per sparse layer. The router selects two each time. The total active fraction under those assumptions is

$$
0.04 + 0.96(2/64) = 0.07.
$$

That is 21B active parameters for 300B total. At four bits, 6 GB are shared and 4.5 GB of expert weights are requested per step. Suppose all shared weights are local and the requested expert bytes have cache hit fraction $h$. Expected missing bytes in GB are $4.5(1-h)$. At $h = 0.9$, that is 0.45 GB. To move no more than a 0.5 GB weight file, $h$ must reach $1 - 0.5/4.5$, about 88.89%.

The 90% hit rate is an input to this example. It is not a measurement. Routing locality, cache capacity and workload determine whether it can happen. A resident 1B model could need no NAS traffic. Even at a perfect hit rate, the sparse model still performs its active computation. This does not convert a dense model to a sparse one. See [model offloading concepts](https://huggingface.co/docs/accelerate/main/en/concept_guides/big_model_inference).

### Two eviction policies, two different winners

Run `python expert_lab.py --compare`. Both policies keep two decoded experts and use the same generated inputs within each workload. The frequency policy halves its eight counters periodically and uses recency to break ties. Each miss must fit the incoming expert into the cache before projecting.

| Synthetic workload | Least recently used | Aged frequency | Logical bytes saved by frequency |
| --- | ---: | ---: | ---: |
| Recurring pair and scans | 148480 B | 118320 B | 30160 B |
| Sequential | 20880 B | 48720 B | −27840 B |

In these runs the policies produced identical routes and outputs for each workload. The frequency policy reduced logical reads by 20.31% on the mixed trace and increased them on the sequential trace. Measure a representative trace before choosing a policy. The browser replay uses the sequential trace and recency eviction.

## 6. Try a retrieval benchmark

`python benchmark.py` writes 1000 generated documents in a temporary directory, builds and refreshes an index, and checks 100 unique marker searches. A reference run produced 3000 passages, reused 1000 files on refresh, and found the correct document and first line at rank one in all 100 searches. This tests exact marker retrieval on a small synthetic corpus. It says nothing about semantic question answering, the quality of generated answers or performance across a full 500 GB volume.
