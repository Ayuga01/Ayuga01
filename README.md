<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Ayush Gupta. Mechanical engineer by degree, AI engineer by choice. Two gears turn, come apart into points, and re-form as a search graph.">
</picture>

Hi, I'm Ayush. I came into computing sideways, through a mechanical engineering degree with a minor in AI/ML. Machines taught me to care how a thing works and how it fails, and I took that habit with me. When I wanted to understand AI search, I wrote a vector database in C++ instead of importing one.

Now I'm an AI Engineering Intern at AirDawg Labs, where I build the systems that check whether an LLM's answer can be trusted.

<a href="https://portfolio01-seven-liart.vercel.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-portfolio-dark.svg"><img src="assets/btn-portfolio-light.svg" height="40" alt="Portfolio"></picture></a>
<a href="https://www.linkedin.com/in/ayush-gupta-1ba1122a5/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" height="40" alt="LinkedIn"></picture></a>
<a href="mailto:ayuga.dev01@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-email-dark.svg"><img src="assets/btn-email-light.svg" height="40" alt="Email"></picture></a>

## How I got here

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/journey-dark.svg">
  <img src="assets/journey-light.svg" width="100%" alt="A gear rolls along a timeline. 2022: mechanical degree at KNIT. 2024: first apps. 2025: first ML models and Amazon ML Summer School. November 2025: Infosys Springboard. April 2026: vector database in C++. July 2026: AirDawg Labs.">
</picture>

## Play a round

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/game-dark.svg">
  <img src="assets/game-light.svg" width="100%" alt="Spot the hallucination. Three claims about me. One is made up.">
</picture>

Catching made-up answers is a big part of my job. Pick the claim you don't believe and click it.

<details>
<summary><b>1. I finished in the top 5% of a coding contest with 146,922 people in it.</b></summary>
<br>
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/verdict-true-dark.svg"><img src="assets/verdict-true-light.svg" height="52" alt="True"></picture>

That was TCS CodeVita Season 13. I ranked 6,507th worldwide.

</details>

<details>
<summary><b>2. I sped up my vector database by adding a KD-tree.</b></summary>
<br>
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/verdict-false-dark.svg"><img src="assets/verdict-false-light.svg" height="52" alt="Made up"></picture>

You caught it. The KD-tree was slower than checking every single vector, at about 12 ms against 7 ms. A different index, HNSW, got it down to about 0.3 ms.

</details>

<details>
<summary><b>3. I built an app that looks at your desk and gives it a chaos score.</b></summary>
<br>
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/verdict-true-dark.svg"><img src="assets/verdict-true-light.svg" height="52" alt="True"></picture>

It spots the clutter through your webcam and delivers a verdict. [Scan your own desk](https://messy-desk-scanner.streamlit.app/), if you dare.

</details>

## How I work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/principles-dark.svg">
  <img src="assets/principles-light.svg" width="100%" alt="Split before you prompt. Retrieve before you trust. Measure before you ship.">
</picture>

<details>
<summary><b>What taught me each one</b></summary>

- **Split.** One giant prompt was slow and hard to check. Giving each section of an article to its own agent cut the time by 28%.
- **Retrieve.** Some citations looked real and weren't. My writing agents can now cite only pages their search returned, and a review of 67 claims found no fabricated citations.
- **Measure.** The model wasn't slow, the workflow was. Running five checks at once took an evaluation from about 175 seconds to 60.

</details>

## Things I've made

<a href="https://github.com/Ayuga01/vector_db_from_scratch"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-vectordb-dark.svg"><img src="assets/card-vectordb-light.svg" width="272" alt="VectorDB: finds similar things fast. Built from scratch in C++."></picture></a>
<a href="https://blogagent-01.streamlit.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-blogagent-dark.svg"><img src="assets/card-blogagent-light.svg" width="272" alt="BlogAgent: AI agents that research and write an article together."></picture></a>
<a href="https://ragcipe.vercel.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-ragcipe-dark.svg"><img src="assets/card-ragcipe-light.svg" width="272" alt="Ragcipe: photo of your ingredients in, recipe out."></picture></a>

Click a card to open it, or look inside each one here:

<details>
<summary><b>Inside VectorDB</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/vectordb-dark.svg">
  <img src="assets/vectordb-light.svg" width="100%" alt="Average query time over 100,000 vectors: HNSW about 0.3 ms with 98.8% recall, brute force about 7 ms, KD-tree about 12 ms.">
</picture>

- **HNSW** links each vector to a varied set of its neighbours, then walks the graph toward the query. The banner at the top of this page shows the same idea in two dimensions.
- **KD-tree** can rarely rule out a branch when there are 128 dimensions, so it visits most of the tree and pays for the extra steps.
- **Document questions** are matched against stored text and answered by Llama 3.2 running locally.

Measured on the first 100,000 vectors of SIFT1M. [Code](https://github.com/Ayuga01/vector_db_from_scratch) · [Benchmark method](https://github.com/Ayuga01/vector_db_from_scratch#benchmark)

</details>

<details>
<summary><b>Inside BlogAgent</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blogagent-dark.svg">
  <img src="assets/blogagent-light.svg" width="100%" alt="BlogAgent flow: the router sends a topic to the researcher or straight to the orchestrator, which hands sections to parallel workers. The reducer merges them.">
</picture>

- **Router** decides whether the topic needs fresh sources.
- **Researcher** searches the web and removes duplicate evidence.
- **Orchestrator** plans the sections and starts one worker for each.
- **Reducer** merges the sections and adds diagrams where they help.

Built with LangGraph, OpenAI, Gemini and Tavily. [Live demo](https://blogagent-01.streamlit.app/) · [Code](https://github.com/Ayuga01/BlogAgent)

</details>

<details>
<summary><b>Inside Ragcipe</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ragcipe-dark.svg">
  <img src="assets/ragcipe-light.svg" width="100%" alt="Ragcipe example: tomato, egg and carrot are found in a photo, then a keyword ranking and a vector ranking are combined into one list of recipes.">
</picture>

- **Gemini Vision** lists the ingredients in the photo, and you can edit the list.
- **Two searches**, one by keyword and one by meaning, are merged into a single ranking.
- **Web search** takes over when too few stored recipes match.
- **A substitution agent** suggests swaps for whatever you're missing.

Built with FastAPI, LangGraph, React and Supabase. [Live demo](https://ragcipe.vercel.app) · [Code](https://github.com/Ayuga01/ragcipe)

</details>

## My toolbox

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolbox-dark.svg">
  <img src="assets/toolbox-light.svg" width="100%" alt="Python, C++, SQL, LangGraph, LangChain, MCP, RAG, OpenAI, Gemini, Hugging Face, Ragas, LangSmith, FastAPI, Django, PostgreSQL, pgvector, Supabase, Pinecone, ChromaDB, Docker, React, TensorFlow, Keras, scikit-learn, Linux and Git.">
</picture>

## More about me

<details>
<summary><b>What I'm curious about right now</b></summary>

- Evaluations that tell you more than a pass or a fail
- How agents should remember things
- Search that admits when it isn't sure

</details>

<details>
<summary><b>Where I've worked</b></summary>
<br>

**AI Engineering Intern, AirDawg Labs** (Jul 2026 to present)

I build evaluation services and review tools that test LLM answers for hallucinations, weak grounding, prompt injection and leaked personal data. I also built the majority-vote retries, cross-verification and failure diagnostics behind them.

**AI Intern, Infosys Springboard** (Nov 2025 to Jan 2026)

I built an MCP server that answers plain-language questions about cryptocurrencies with a price forecast, a confidence score and a chart. I also served the forecasts through FastAPI and tracked their errors to know when to retrain.

</details>

<details>
<summary><b>What I've made faster</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/results-dark.svg">
  <img src="assets/results-light.svg" width="100%" alt="Before and after. LLM evaluation run at AirDawg Labs: about 175 to 60 seconds. Vector search query in VectorDB: about 7 to 0.3 milliseconds at 98.8% recall. Article generation in BlogAgent: 99.8 to 72.0 seconds.">
</picture>

</details>

<details>
<summary><b>Education and achievements</b></summary>

- **B.Tech in Mechanical Engineering, minor in AI/ML**, Kamla Nehru Institute of Technology, 2022 to 2026. CGPA 8.9/10.
- **TCS CodeVita Season 13:** ranked 6,507 of 146,922.
- **Amazon ML Summer School 2025:** selected for Amazon's machine learning program.

</details>
