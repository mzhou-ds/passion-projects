# Open AI Is Plumbing: Chatbots Are 14% of Downloads, and Qwen Owns the Shelf

**Build #99, Musing with Mike, 2026-12-17. Topic: tech-industry.**

Everyone argues about open AI by arguing about flagship models. Llama vs
Qwen vs DeepSeek. Benchmarks, license terms, who released what this month.
I wanted to know what people actually pull. So I took a census of Hugging
Face, the registry where open weights live, and weighted everything by
downloads instead of headlines.

The top 5,000 models on Hugging Face get 2.76 billion downloads a month.
The number one model is not a chatbot. It is `all-MiniLM-L6-v2`, a 22
million parameter embedding model from 2022, at 146 million downloads a
month. Number two is a time-series forecaster with 57 likes. Number three
is a Whisper port for Apple devices. GPT-2 is still number nine. BERT is
number ten. Text generation, the thing the whole open-vs-closed debate is
about, is 14.1% of downloads. Add multimodal LLMs and you get to 30.7%.
The rest is plumbing. Embeddings, speech, rerankers, legacy NLP, and
models nobody has touched in years, pulled by machines on a schedule.

## Why this would surprise someone who knows the field

People who follow open AI know Qwen is popular and Llama is gated. They
know embeddings matter. What nobody had measured is the registry as a
market, download-weighted, with repacks credited back to whoever made the
weights. Do that and three rankings invert. First, the chatbot is a
minority of demand. Second, the biggest weights maker is not close:
Qwen's weights are 17.6% of all top-5,000 downloads once you count the
quantized repacks people actually install, against 0.5% for meta-llama.
That is not a gap, it is a different league. Third, the second biggest
weights ecosystem is not a frontier lab at all. It is the embedding stack
out of a German university lab, sentence-transformers plus nreimers plus
cross-encoder, at 9.9%. Ahead of Google. Ahead of Meta and OpenAI
combined. The folk story says open AI is a race between labs. The
download data says it is a supply chain, and the labs are not the part
that touches the customer.

## What I did

1. Pulled the top 5,000 models by 30-day downloads from the public
   Hugging Face API on 2026-12-17, with likes, pipeline tag, license,
   gating, creation and last-modified dates, tags, and safetensors
   parameter counts. Rank 5,000 still gets 37,512 downloads a month, so
   this is the demand head, not the whole registry.
2. Pulled the top 1,000 by likes (the hype census), the 2,000 newest
   repos (the supply firehose), and full catalogs for 37 named orgs:
   labs, infra shops, and repackagers.
3. Credited every derivative repo back to its underlying weights using
   the `base_model` tag. 51.6% of top-5,000 models carry one. That gives
   two views of the market: whose repo people pull from, and whose
   weights they end up running.
4. Hand-mapped the origin country of the underlying weights where
   attribution is unambiguous (Qwen and BAAI to China, google and
   facebook to the US, and so on). 22.2% of downloads stay unclassified
   rather than guessed.
5. Ran a log-log regression of downloads on likes, age, staleness,
   gating, derivative status, license, and pipeline group, to price the
   gating tax and the hype elasticity.

Downloads need one honest caveat up front. A Hugging Face download is a
file pull in the last 30 days, not a person. CI jobs, app installs, and
pipelines re-fetching weights all count. That inflates plumbing models
exactly because plumbing is what machines pull on a schedule. I treat
that as the finding, not a flaw in it: this is machine demand, and
machine demand is what a registry actually serves. Where one model could
distort a number, I show the sensitivity. Excluding the single weirdest
model, `autogluon/chronos-2`, embeddings rise to 21.5% of downloads and
time-series forecasting collapses from 6.1% to 1.5%.

## Findings

**1. The chatbot is 14% of open AI. Embeddings are the biggest category.**
Embeddings and reranking take 20.5% of top-5,000 downloads.
Multimodal LLMs take 16.6%, text-generation LLMs 14.1%, speech and audio
12.5%, legacy NLP 8.0%. The median downloaded model, among the 54.8% of
downloads with a safetensors parameter count, is 137 million parameters.
64.9% of sized downloads are models of 500M parameters or less. Open AI
in production is small, old, and boring, and that is why it works.

![Pipeline groups](charts/01_pipeline_groups.png)
![Model size](charts/07_model_size.png)

**2. Demand is a head, not a tail.** The top 10 models take 22.7% of
downloads. The top 100 take 48.9%. The top 1,000 take 83.7%. The Gini
coefficient inside the top 5,000 is 0.79, and the whole 2.76 billion
downloads a month behaves like about 114 equal-sized models run by about
39 equal-sized authors. There are 1,266 authors in the top 5,000. Almost
none of them matter for demand.

![Concentration](charts/03_concentration.png)

**3. Middlemen run the shelves.** 46.5% of downloads are derivative repos:
quantizations, format conversions, finetunes, uncensored variants. GGUF
repacks alone are 20.8%. Repos run by known repackagers (unsloth,
Comfy-Org, lmstudio-community, bartowski, mradermacher, and friends)
take 17.8% of all downloads, and that is a floor, since another 24.0% of
downloads sit with authors I could not classify. unsloth and Comfy-Org
each pull more downloads than Google, OpenAI, Meta, or Microsoft pull
from their own repos. If you make weights, your customer is increasingly
a repackager, and the repackager owns the shelf space, the format, and
the relationship. This is the marketplace lesson from Lyft and DoorDash
all over again. The supply side thinks it is the product. The
distribution layer is the product.

![Repo vs weights](charts/02_repo_vs_weights.png)

**4. Qwen is the default substrate, and Meta gated itself out.** Credit
repacks back to the weights maker and Qwen jumps from 6.8% of downloads
(its own repos) to 17.6% (its weights everywhere). All of Alibaba,
Qwen plus Alibaba-NLP plus Wan, is 19.5%. Meta across facebook,
FacebookAI, and meta-llama is 3.5%, and meta-llama alone is 0.5%. The
full catalog comparison is starker. Qwen's 471 models pull 188 million
downloads a month, median 12,563 per model. meta-llama's 70 models pull
10.2 million, median 2,006, with 30% of the catalog under 100 downloads
a month. Gated models are 1.8% of top-5,000 downloads, and in the
regression a gated model gets about 44% fewer downloads than an
otherwise similar ungated one. Some of that is selection, since labs
gate their flagships. But the direction is not subtle. Every click of
friction is a subsidy to the ungated competitor, and right now that
competitor is in Hangzhou.

**5. In LLMs specifically, China already won the download war.** Across
all model types, Chinese-origin weights are 30.0% of downloads and
US-origin weights are 30.2%, a dead heat, with 22.2% unclassified. But
restrict to LLM and multimodal LLM downloads, 845 million a month, and
China is 54.3% against 23.7% for the US. Europe, for all the Mistral
headlines, is 1.3% of LLM downloads. Whatever you think about the
frontier race, the open-weights substrate that developers actually
install is majority Chinese, and it got there on small models, permissive
licenses, and relentless release cadence, not on one flagship.

**6. A fifth of demand runs on pre-ChatGPT repos, and 42% has not been
updated in a year.** Repos created in 2022 or earlier take 22.5% of
downloads. (Creation dates floor at Hugging Face's March 2022 migration,
so BERT and GPT-2 look younger than they are. The true vintage share is
higher.) 41.8% of downloads go to models not modified in over a year,
23.3% to models untouched for over two years. This is the zombie core
from the npm census, one layer up. Production AI has a long memory and
no upgrade path, which is either stability or technical debt depending
on whether the model still works.

![Vintage](charts/04_vintage.png)

**7. Likes are marketing. Downloads are demand. They barely overlap.**
Only 270 of the 1,000 most-liked models are also in the 1,000
most-downloaded. The Spearman correlation between likes and downloads
in the top 5,000 is 0.37. The median top-1,000-downloaded model has 177
likes. In the regression, 10x the likes buys 1.8x the downloads. The
extremes tell it plainly. `autogluon/chronos-2` gets 128.8 million
downloads a month and 57 likes, 2.26 million downloads per like. Some
pipeline somewhere pulls it constantly and no human has ever applauded.
At the other end, DeepSeek-R1 and Qwen3.8-27B get about 160 downloads
per like. They are famous. Fame and use are different economies, and
only one of them pays for compute.

![Hype vs use](charts/05_hype_vs_use.png)

**8. Supply is a firehose of unlabeled automation.** The 2,000 newest
repos were created inside a 10.2 hour window, an implied upload rate of
about 4,700 models a day, from 937 different authors. Only 35.3% carry a
pipeline tag. The single biggest uploader in the window posted 185
repos. Catalog size means nothing for demand. mlx-community has 6,001
models with a median of 56 downloads a month. TheBloke has 3,863 models
at a median of 29. Qwen has 471 models at a median of 12,563. The
registry is not a library. It is a warehouse with a very good front
shelf, and the front shelf is the top 100.

![Org catalogs](charts/06_org_catalogs.png)

**9. "Open" mostly means permissive now, because permissive is what
gets pulled.** Apache-2.0 is 57.8% of downloads and MIT is 21.4%.
Permissive licenses together are 79.4%. Custom "other" licenses are
10.6% and no license at all is 5.0%. The license wars were settled by
the download button.

## What this means if you build or buy AI

If you are a lab, your release strategy is a distribution strategy.
Ungated, permissive, small, and in every format on day one beats a
better flagship behind a form. Qwen's median model out-pulls Llama's
median model six to one, and the repackagers multiply that.

If you are buying or building on open weights, your real dependencies
are probably a 2022 embedding model, a Whisper port, and a quantizer you
have never heard of, not the model in the press release. Audit the
plumbing. That is where the blast radius is.

If you are watching the geopolitics, watch the substrate, not the
keynote. The installed base of open LLMs is already majority
Chinese-origin by downloads. Standards follow installed bases.

## Caveats

Downloads are 30-day file pulls, not users, and automated pulls inflate
infrastructure models. The top 5,000 is the demand head; the long tail
beyond rank 5,000 is excluded, so concentration inside the full registry
is even higher than reported. Base-model attribution depends on authors
tagging derivatives honestly, so the repackager and Qwen shares are
floors. Origin mapping is hand-done for unambiguous authors only, with
22.2% of downloads unclassified. Parameter counts cover 54.8% of
downloads. Repo creation dates floor at March 2022. The regression is
descriptive, not causal; R-squared is 0.22, because most of what makes a
model get pulled is which pipeline hardcoded it, and that is not in the
data.

## Reproduce

```
pip install -r requirements.txt
python src/01_fetch.py     # live census from the HF API, ~1 minute
python src/02_analyze.py   # findings.json, data/*.csv, charts/*.png
python src/03_explorer.py  # explorer.html, top 300 searchable
```

Raw snapshot from 2026-12-17 is in `data/raw/`, so the analysis reruns
offline against the exact numbers in this README. `explorer.html` is a
searchable table of the top 300. Sources: Hugging Face public API
(`huggingface.co/api/models`), no key required.
