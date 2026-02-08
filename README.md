# 🧠 Recursive Language Model (RLM) with Qwen 2.5 & SQLite FTS

> **An Agentic Search Implementation based on arXiv:2512.24601** > *Forget Vector Databases. Use Agentic Recursive Search.*

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![LLM](https://img.shields.io/badge/Model-Qwen2.5%20Coder%207B-purple)
![Database](https://img.shields.io/badge/Storage-SQLite%20FTS5-green)

## 📖 About The Project

This project is a Proof of Concept (PoC) implementation of **Recursive Language Models (RLM)**. Unlike traditional RAG (Retrieval Augmented Generation) which relies on vector embeddings and similarity search, this RLM uses **Agentic SQL Search**.

The LLM (Qwen 2.5 Coder) acts as an intelligent agent that:
1.  **Writes SQL queries** to find exact keywords or logic (e.g., `"budget AND 2024"`).
2.  **Iterates** if the initial search fails.
3.  **Reads specific chunks** of text to answer complex questions.
4.  **Persists data** in isolated SQLite databases for each session.

### Key Features
* **🚫 No Vector Database:** Uses standard SQLite with **FTS5 (Full-Text Search)** for instant, keyword-based retrieval.
* **🤖 Agentic Workflow:** The model decides *what* to search and *when* to stop.
* **💾 Session Isolation:** Every chat session gets its own isolated database file (`sessions/session_xyz.db`). Data never leaks between users.
* **⚡ Local & Private:** Runs entirely offline using **Ollama** and local Python files.
* **📄 Multi-Format:** Supports PDF and TXT file uploads.

---

## 🛠️ Tech Stack

* **Engine:** [Ollama](https://ollama.com) (running `qwen2.5-coder:7b`)
* **Backend:** Python 3.10+
* **Frontend:** Streamlit
* **Database:** SQLite3 with FTS5 Extension
* **Orchestration:** Custom Recursive Loop (No LangChain/LlamaIndex bloat)

---

## 🚀 Getting Started

### Prerequisites
1.  **Install Python 3.10+**
2.  **Install Git**
3.  **Install Ollama:** [Download here](https://ollama.com)

### Installation

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/rlm-poc-qwen.git](https://github.com/YOUR_USERNAME/rlm-poc-qwen.git)
    cd rlm-poc-qwen
    ```

2.  **Set up Virtual Environment (Optional but Recommended)**
    ```bash
    python -m venv venv
    # Windows:
    .\venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Pull the LLM**
    Open your terminal and run:
    ```bash
    ollama run qwen2.5-coder:7b
    ```
    *(Wait for the download to finish, then you can exit the chat with `/bye`)*

5.  **Configure Environment**
    Create a `.env` file in the root directory:
    ```ini
    LLM_BASE_URL="http://localhost:11434/v1"
    LLM_API_KEY="ollama"
    MODEL_NAME="qwen2.5-coder:7b"
    ```

---

## 🏃‍♂️ Usage

1.  **Ensure Ollama is running**
    ```bash
    ollama serve
    ```

2.  **Run the Streamlit App**
    ```bash
    streamlit run app.py
    ```

3.  **Interact with the UI**
    * Open your browser at `http://localhost:8501`.
    * **Upload** a PDF document in the sidebar.
    * Click **"Index File"** to process it into SQLite.
    * **Chat** with your document!
    * Use **"Start New Session"** to clear memory and start fresh.

---

## 📂 Project Structure

```text
rlm-poc-qwen/
├── .env                 # API keys & Config
├── .gitignore           # Ignored files (DBs, venv)
├── app.py               # Main Entry Point (UI)
├── requirements.txt     # Python dependencies
├── sessions/            # 🔒 Isolated User Databases (*.db)
└── src/
    ├── core/
    │   ├── agent.py     # The Recursive Loop (The "Brain")
    │   ├── db.py        # SQLite FTS Manager
    │   ├── llm.py       # Ollama Client
    │   └── tools.py     # SQL Search Tools
```
## 🧠 How It Works (The "Loop")

1.  **User Question:** "What are the reasons for the flood?"
2.  **LLM Thought:** *I need to search for 'flood' and 'reason'.*
3.  **Action:** The LLM executes Python code:
    ```python
    print(tools.search("flood AND reason"))
    ```
4.  **Observation:** The Database returns:
    > `[ID: 45] ...heavy rainfall caused the flood...`
5.  **Refinement:** The LLM decides to read the full chunk:
    ```python
    print(tools.read_chunk(45))
    ```
6.  **Final Answer:** The LLM synthesizes the text and replies to the user.

---

## 🤝 Contributing

Contributions are welcome! Please fork the repository and create a pull request.

1.  **Fork the Project**
2.  **Create your Feature Branch**
    ```bash
    git checkout -b feature/AmazingFeature
    ```
3.  **Commit your Changes**
    ```bash
    git commit -m 'Add some AmazingFeature'
    ```
4.  **Push to the Branch**
    ```bash
    git push origin feature/AmazingFeature
    ```
5.  **Open a Pull Request**

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 🙏 Acknowledgements

* **Paper:** [Recursive Language Models (arXiv:2512.24601)](https://arxiv.org/abs/2512.24601)
* **Model:** [Qwen Team](https://github.com/QwenLM/Qwen2.5) for the amazing Coder model.
* **Tools:** [Streamlit](https://streamlit.io) & SQLite.
