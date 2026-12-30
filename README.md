<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Ayush Gupta, AI engineer working on LLM evaluation, agents and search. Beside the name, a search moves point by point through a graph to the one nearest its target.">
</picture>

I'm an AI Engineering Intern at AirDawg Labs, where I build Python services that check LLM answers for hallucinations, prompt injection and leaked personal data. In my own projects I build agent workflows and retrieval systems, including a vector database written from scratch in C++.

<a href="https://portfolio01-seven-liart.vercel.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-portfolio-dark.svg"><img src="assets/btn-portfolio-light.svg" height="40" alt="Portfolio"></picture></a>
<a href="https://www.linkedin.com/in/ayush-gupta-1ba1122a5/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" height="40" alt="LinkedIn"></picture></a>
<a href="mailto:ayuga.dev01@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-email-dark.svg"><img src="assets/btn-email-light.svg" height="40" alt="Email"></picture></a>

## Things I made faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/results-dark.svg">
  <img src="assets/results-light.svg" width="100%" alt="Before and after. LLM evaluation run at AirDawg Labs: about 175 to 60 seconds. Vector search query in VectorDB: about 7 to 0.3 milliseconds at 98.8% recall. Article generation in BlogAgent: 99.8 to 72.0 seconds.">
</picture>

## Projects

### VectorDB

A vector database in C++ with three search indexes, a browser UI and question answering over your own documents.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/vectordb-dark.svg">
  <img src="assets/vectordb-light.svg" width="100%" alt="Average query time over 100,000 vectors: HNSW about 0.3 ms with 98.8% recall, brute force about 7 ms, KD-tree about 12 ms.">
</picture>

**[Code](https://github.com/Ayuga01/vector_db_from_scratch)** · **[Benchmark method](https://github.com/Ayuga01/vector_db_from_scratch#benchmark)**

<details>
<summary><b>How it works</b></summary>

- **HNSW** links each vector to a varied set of its neighbours, then walks the graph toward the query. The banner at the top of this page shows the same idea in two dimensions.
- **KD-tree** came out slower than brute force. With 128 dimensions it can rarely rule out a branch, so it visits most of the tree and pays for the extra steps.
- **Document questions** are embedded with `nomic-embed-text`, matched against stored chunks, and answered by Llama 3.2 running locally in Ollama.
- **Benchmark:** the first 100,000 vectors of SIFT1M, averaged over 1,000 queries on one thread of an Apple M6.

</details>

### BlogAgent

A team of LangGraph agents that researches a technical topic, plans an article and writes its sections in parallel.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blogagent-dark.svg">
  <img src="assets/blogagent-light.svg" width="100%" alt="BlogAgent flow: the router sends a topic to the researcher or straight to the orchestrator, which hands sections to parallel workers. The reducer merges them.">
</picture>

**[Live demo](https://blogagent-01.streamlit.app/)** · **[Code](https://github.com/Ayuga01/BlogAgent)**

<details>
<summary><b>How it works</b></summary>

- **Router** (Gemini) decides whether the topic needs fresh sources or can be written without them.
- **Researcher** searches the web with Tavily and removes duplicate evidence.
- **Orchestrator** (OpenAI) plans the sections and starts one worker for each.
- **Reducer** merges the sections and adds diagrams where they help.

Running the workers in parallel cut total time by 28%, from 99.8 to 72.0 seconds.

</details>

### Ragcipe

Take a photo of your ingredients and get recipes that fit your diet, with substitutes for anything you're missing.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ragcipe-dark.svg">
  <img src="assets/ragcipe-light.svg" width="100%" alt="Ragcipe example: tomato, egg and carrot are found in a photo, then a keyword ranking and a vector ranking are combined into one list of recipes.">
</picture>

**[Live demo](https://ragcipe.vercel.app)** · **[Code](https://github.com/Ayuga01/ragcipe)**

<details>
<summary><b>How it works</b></summary>

- **Gemini Vision** lists the ingredients in the photo, and you can edit the list.
- **Hybrid search** runs BM25 and pgvector side by side, then merges the two rankings with reciprocal rank fusion.
- **Web search** through Tavily takes over when too few stored recipes match.
- **A substitution agent** suggests swaps for missing ingredients.

Built with FastAPI, LangGraph, React and Supabase.

</details>

## Background

<details>
<summary><b>Experience</b></summary>
<br>

**AI Engineering Intern, AirDawg Labs** (Jul 2026 to present)

- Cut a full LLM evaluation run from about 175 to 60 seconds by making five calls in parallel.
- Built majority-vote retries, cross-verification and failure diagnostics for the evaluation platform.
- Work across Python, FastAPI, Django, React and Supabase.

**AI Intern, Infosys Springboard** (Nov 2025 to Jan 2026)

- Built an MCP server that answers plain-language questions about cryptocurrencies with a price forecast, a confidence score and a chart.
- Served live prices and LSTM forecasts through FastAPI, and tracked prediction error to detect drift and trigger retraining.

</details>

<details>
<summary><b>Skills</b></summary>
<br>

| Area | Tools |
|---|---|
| Languages | Python, C++, SQL |
| Agents and LLMs | LangGraph, LangChain, MCP, tool calling, OpenAI, Gemini, Hugging Face |
| Retrieval and evaluation | RAG, pgvector, Pinecone, ChromaDB, Ragas, LangSmith |
| Machine learning | TensorFlow, Keras, scikit-learn |
| Backend | FastAPI, Django, PostgreSQL, Supabase, React, Docker, Linux, Git |

</details>

<details>
<summary><b>Education and achievements</b></summary>

- **B.Tech in Mechanical Engineering, minor in AI/ML**, Kamla Nehru Institute of Technology, 2022 to 2026. CGPA 8.9/10.
- **TCS CodeVita Season 13:** ranked 6,507 of 146,922 participants, in the top 4.5%.
- **Amazon ML Summer School 2025:** selected for Amazon's machine learning program.

</details>
