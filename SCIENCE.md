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

## 7. Learn which experts to keep

[Open the neural cache](https://mesoohonie.github.io/data-seeker/#cache) or run the commands below. Python performs the training and file reads. The browser compares recorded results.

```sh
python learning_lab.py --slots 2
python learning_lab.py --all-slots
python replication.py
```

**Question.** Can a small network decide what to evict without changing a single output? A router asks for a specific expert. On a miss in a full cache, keep the most promising incumbents and free one slot. The incoming expert must be loaded. Every online rule sees the same ordered requests and always computes the original projection.

**Training.** Four synthetic route streams use separate seeds 101–104. A training label is one if the candidate reappears within the next four requests. The inputs available at decision time are reciprocal age, reciprocal interval between the last two uses, four recent frequency fractions (windows of 4, 8, 16 and 32), adjacency to the incoming expert on the circular router and a flag for use two requests ago. Unknown ages and intervals contribute zero. Only the last 32 requests are stored.

[ReuseNet](reuse_net.py) has 81 trainable scalars, including biases. Starting with Glorot uniform weights, we fit eight epochs on 3,503 examples with batches of 32 and [Adam](https://arxiv.org/abs/1412.6980). The predicted reuse score $p$, logit $z$ and binary cross-entropy loss are

$$
z=v^T\tanh(Wx+b)+c, \quad p=\sigma(z), \quad
\ell(z,y)=\max(z,0)-yz+\log(1+e^{-|z|}).
$$

The output derivative is $p-y$. Central finite differences check every trainable scalar for both labels. The score is a ranking signal. Calibration as a probability on production workloads is untested. Adjacency in particular is specific to this router.

**Evaluation.** The fitted weights stay fixed. Workloads use unseen sequences from the same synthetic lab. A separate [offline evaluator](cache_bound.py) evicts the resident whose next use is farthest away. Under fixed order, unit-size blocks, empty start and mandatory admission, this is Bélády's optimum. The reference sees the future only after online evaluation. Exhaustive dynamic programming checks it on all three-ID sequences up to length six. [Learning-based cache replacement](https://arxiv.org/abs/2006.16239) also studies the gap to this optimum. Our training target is short-horizon reuse.

| Held-out trace, two slots | Requests | Recency | Aged frequency | Neural | Offline minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Changing focus | 256 | 139 | 147 | 132 | 116 |
| Random directions | 256 | 207 | 211 | 193 | 162 |
| Recurring pair and scans | 64 | 64 | 51 | 64 | 48 |
| Sequential | 64 | 9 | 21 | 9 | 9 |

Entries are file loads. Every load reads 2,320 logical bytes. The three live policies produced identical layer outputs. Each also matched the separate resident reference within $10^{-12}$. Scoring, training and metadata have costs. On tiny files the neural method can take longer, even if it reads fewer bytes.

### Replicate across different seeds

[Raw results](replication.json) contain all 96 runs of [replication.py](replication.py). Each starts with an empty two-slot cache, executes 128 vectors and makes 256 expert requests. For each of four generators we paired the same 24 seeds (2000–2023) across policies. We resampled whole paired runs with replacement 4,000 times. The interval uses the nearest-rank 2.5th and 97.5th percentiles of the mean load difference. Positive values favour the network.

| Generator | Neural wins / ties / losses vs recency | Mean loads saved vs recency | 95% bootstrap interval | Mean saved vs frequency |
| --- | --- | ---: | ---: | ---: |
| Changing focus | 23 / 0 / 1 | 5.54 | 4.29 to 6.83 | 9.54 |
| Random directions | 23 / 1 / 0 | 7.71 | 6.29 to 9.00 | 11.92 |
| Return and scan | 6 / 11 / 7 | −0.04 | −0.54 to 0.46 | −55.33 |
| Sweeping sectors | 24 / 0 / 0 | 7.38 | 6.21 to 8.50 | 62.29 |

The generator families overlap training, individual test sequences do not. The repeated sweep and return generators differ from the fixed examples above. Intervals describe sensitivity to the sampled seeds, conditional on this one fitted model. Aged frequency won every return-and-scan run against the network. Do not choose an eviction policy by its most flattering workload.

## 8. Split 128 GB across layers

**A separate scenario.** Consider eight independent layers of eight equal-sized experts each. A hypothetical 300B four-bit model has 150 GB of raw weights. Assign 6 GB to shared weights. The other 144 GB divide into 64 blocks of 2.25 GB each. With 16 GB reserved for the system, runtime, context and transfer buffers, the number of slots is

$$
B=\left\lfloor(128-16-6)/2.25\right\rfloor=47.
$$

This toy layout has eight experts per layer. Section 5 uses 64 per layer. Their active fractions and traffic calculations are different. Neither layout describes a measured commercial model.

[Profile](memory_plan.py) each layer's first half. For LRU, a repeated ID is a hit at capacity $k$ exactly when fewer than $k$ distinct other IDs intervened. A reuse-distance histogram gives the entire miss curve $C_i(k)$ in a single pass. First uses always miss. Compare that curve with eight independent cache simulations in the tests.

For $i$ layers and exactly $b$ slots, [the allocation solver](layer_budget.py) computes

$$
D_i(b)=\min_{1\le k\le 8}\{D_{i-1}(b-k)+C_i(k)\}.
$$

Set $D_0(0)=0$ and invalid states to infinity. Choose the least cost over $b\le B$. Each feasible allocation has a final layer choice and a smaller feasible subproblem. Replacing that subproblem by a cheaper solution improves the whole plan. This establishes optimality for the supplied additive curves. With $L$ layers and $K$ choices, time is $O(LBK)$ and memory is $O(LB)$. Greedy allocation can fail when a second slot saves little and a third saves much more.

We freeze the allocation and test on the second half with cold caches. The near-equal baseline assigns leftover slots to the layers that benefited most on calibration. Both use LRU. The default generator uses seeds 3100–3107 for calibration and 4100–4107 for evaluation.

| Allocation | Slots by layer | Calibration misses | Held-out misses |
| --- | --- | ---: | ---: |
| Balanced | 6, 6, 6, 6, 6, 6, 6, 5 | 437 | 430 |
| Dynamic programming | 3, 8, 8, 3, 6, 8, 8, 3 | 247 | 289 |

The held-out reduction is $(430-289)/430=32.79\%$. The chosen blocks occupy 105.75 GB, leaving 0.25 GB beyond the reserve. This is a trace simulation. No 2.25 GB blocks were allocated. The benefit can disappear when routing shifts. Variable block sizes, concurrent requests, compression, prefetch overlap and real storage contention require a different cost model. Do not combine the neural and allocation percentages.

```sh
python memory_plan.py
python memory_plan.py --trace routes.json --ram-mb 128000 --reserved-mb 16000 --shared-mb 6000 --block-mb 2250
```

A private trace is a UTF-8 JSON array of 1–128 layers. Each layer has a nonempty even-length list of ordered expert IDs 0–7. For instance, use `[[0,1,1,0,0,1,1,0],[3,4,4,3,5,6,6,5]]`. The split is chronological and each half starts cold. Input is capped at 4 MB. Use anonymous IDs and keep the log local. Set measured sizes in decimal MB. This estimates traffic without configuring the operating system or loading weights.

## 9. A solver interface for future hardware

[Placement](placement.py) uses one bit $x_i$ per candidate. Keep exactly $k$ of them. $g_i$ is a reuse score and $b_{ij}$ an optional nonnegative benefit for keeping a pair together. The online neural experiment uses zero pair bonuses. The separate example in `placement.py` shows a case where pair bonuses change the decision.

$$
E(x)=P\left(\sum_i x_i-k\right)^2-\sum_i g_i x_i-\sum_{i<j} b_{ij}x_i x_j.
$$

Choose $P=1+\sum_i g_i+\sum_{i<j} b_{ij}$. Any violation costs more than the maximum total benefit. Since $x_i^2=x_i$, the binary linear terms are $P(1-2k)-g_i$, the pair terms are $2P-b_{ij}$ and the offset is $Pk^2$. Substitute $x_i=(1-z_i)/2$ with spin $z_i\in\{-1,1\}$. Our convention uses **negative spin for a selected expert**. Preserve the offset to compare absolute energies. See [binary and Ising models](https://docs.dwavequantum.com/en/latest/quantum_research/qubo_ising.html).

```sh
python placement.py
python learning_lab.py --exchange
```

The second command exports the last eviction from the four-slot changing-focus run as JSON. It contains candidate order, QUBO and Ising coefficients and a classical solution. To try a trusted future adapter in Python, pass a callable to `placement.solve(problem, backend=adapter)` or `learning_lab.Retention(net, backend=adapter)`. The callable receives a copy of the binary problem and returns one integer bit per candidate. Convert a spin result using the stated sign convention. There is no automatic plugin loading.

The CPU sorts individual gains or checks all fixed-size subsets when there are pair bonuses. The problem size is capped at 14 candidates. The validator rejects infeasible or inferior answers by comparing original rewards with the CPU optimum. On this scale the classical check already solves the problem. No quantum service is connected, no quantum processor ran and no speed advantage is claimed.

## 10. Where the research applies

- [MoE-Infinity](https://arxiv.org/abs/2401.14361) investigates request-level expert reuse, prefetching and caching. Its hardware transfer path differs from a NAS. Here we test whether reuse appears before assuming any bandwidth saving.
- [Local routing consistency](https://arxiv.org/abs/2505.16056) studies variation across trained architectures. This motivates a log input and separate calibration and evaluation periods.
- [FlexGen](https://arxiv.org/abs/2303.06865) studies latency-tolerant batched generation under memory constraints. More time can support batched workloads. Throughput does not predict the time to answer one interactive question.
- [SlimCaching](https://arxiv.org/abs/2507.06567) studies placement and co-activation on distributed edge systems. The exact recurrence above assumes independent, additive per-layer miss costs. Pair benefits are a separate small optimization problem here.
