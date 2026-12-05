# GAIA Intelligent Agent

A tool-augmented research agent developed as a final project for the Hugging Face Agents Course, using Qwen2.5-7B-Instruct and Tavily Search.

## Official benchmark result

The course scoring API reported **30.0% (6/20 correct)** on December 5, 2026, meeting the threshold for the Certificate of Excellence. The previous submitted score was 10.0%. The fourth evaluation generated 13 non-Unknown responses and used 15 Tavily search requests; response coverage is not accuracy.

- [Published Hugging Face project](https://huggingface.co/spaces/abhiee07/GAIA-Intelligent-Agent/tree/main)
- [Hugging Face Agents Course](https://huggingface.co/learn/agents-course/en/unit0/introduction)

## Features

- Qwen2.5-7B-Instruct with 4-bit quantization
- Automatic routing to research, local reasoning and arithmetic tools
- Multi-step Tavily web research, caching and bounded search calls
- AST-based arithmetic calculator
- Symbolic operation-table analysis and reversed-text normalization
- Text, PDF text, CSV and XLSX file reading

## Run in Google Colab

1. Open `GAIA_Intelligent_Agent_V4_Public.ipynb` in Google Colab.
2. Select a GPU runtime (for example, T4).
3. Create a Tavily API key and add it to Colab Secrets as `TAVILY_API_KEY`. Enable notebook access. Do not commit the key.
4. Run the notebook cells in order. The first code cell installs dependencies; model loading downloads the weights.
5. The evaluation cells retrieve questions and generate `gaia_answers_v4.json` locally. They do not submit automatically. For a quick custom test, run through the final agent definition and call `intelligent_agent("What is 17 + 25?")` in a new cell.

## Limitations

This is a course project, not a production-ready general-purpose agent. Five benchmark attachments returned HTTP 404 in the reported run. Direct image, audio and video interpretation is not implemented. Search retrieval, model routing and answer formatting may produce incorrect results. Exact scores may vary across runs. Dependencies are unpinned, and the public notebook has not been independently rerun end-to-end since cleanup. The Hugging Face Space hosts source code; inference runs in Colab.

## Repository contents

- `GAIA_Intelligent_Agent_V4_Public.ipynb`: cleaned V4 agent source
- `requirements.txt`: dependency list (PyTorch is provided by Colab)
- `.gitignore`: excludes local secrets, generated answers and downloaded benchmark files

Benchmark answers, credentials and certificate documents are intentionally excluded.
