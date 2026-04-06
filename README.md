You can watch the working demonstration of the AUTO PPT AGENT HERE:
Google Drive Link :

https://drive.google.com/file/d/1G5lyNOES9sJLOJ8o-SaBN_QMPTxTe8NR/view?usp=sharing

# 🚀 Auto-PPT Agent

### *From Idea to Presentation — Instantly with AI*

An autonomous AI-powered system that converts a single text prompt into a complete PowerPoint presentation with structured content.

---

## ✨ Overview

**Auto-PPT Agent** is an intelligent multi-tool system that automates the process of creating presentations.

Instead of manually researching and preparing slides, the system generates them automatically using AI.

> 🎯 One Prompt → Complete Presentation

---

## 🔥 Key Features

* 🧠 **Autonomous AI Agent** — performs tasks independently
* 🔍 **Automatic Topic Research** — gathers data using Wikipedia
* 📝 **Structured Content Generation** — creates slide-wise content
* 💾 **Real PPT Output** — generates downloadable `.pptx` file
* ⚡ **Simple Workflow** — minimal user input required

---

## 🧩 Project Structure

```bash id="5wlg2w"
auto_ppt_agent/
│
├── app.py              # Streamlit UI
├── agent.py            # AI Agent logic
├── client.py           # MCP Client
├── server.py           # MCP Server (tools)
├── requirements.txt
├── .env
│
├── output/
│   └── output.pptx
```

---

## ⚙️ System Flow

```text id="b5b4rv"
User Input
   │
   ▼
Streamlit UI (app.py)
   │
   ▼
Agent (agent.py)
   │
   ▼
Client (client.py)
   │
   ▼
Server (server.py)
 ┌────────────┬────────────┬────────────┐
 │ Search     │ PPT        │ Filesystem │
 └────────────┴────────────┴────────────┘
   │
   ▼
Output PPT File
```

---

## 🚀 How It Works

1. Enter a topic
2. Select number of slides
3. Click Generate

### The system:

* Searches for information
* Generates structured content
* Creates slides
* Saves the presentation

---

## 🤖 Models Used

The system integrates multiple language models for content generation:

* `google/flan-t5-large`
* `meta-llama/Llama-3.1-8B-Instruct`
* `deepseek-ai/DeepSeek-V3`

---

## 🛠️ Technologies Used

* Python
* Streamlit
* Mistral AI
* LangChain
* MCP
* python-pptx
* Wikipedia API

---

## ⚡ Setup

```bash id="6ruo3q"
git clone https://github.com/your-username/auto_ppt_agent.git
cd auto_ppt_agent

python -m venv venv
venv\Scripts\activate  # Windows

pip install -r requirements.txt
before doing running install necessary libraries
streamlit run app.py
you can also run this python agent.py
```

---

## 🎨 Example

**Input:**
Artificial Intelligence

**Output:**

* Title Slide
* Introduction
* Key Concepts
* Applications
* Future Scope

---

## 💡 Highlights

* End-to-end automation
* Modular design
* Minimal user effort
* Practical implementation

---

## 🚀 Future Work

* Voice input
* PDF export
* Cloud deployment
* Multi-language support

---

## 📌 Conclusion

This project shows how AI can automate the process of generating presentations from a single prompt.

---

## 📜 License

MIT License

---

## ⭐ Star this repo if you found it useful!

