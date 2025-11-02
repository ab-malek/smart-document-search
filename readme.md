# MultiPDF Chat App with Ollama 🤖📄

> Local, Private, and Free PDF Chat using Ollama AI

## Introduction

---

The MultiPDF Chat App is a Python application that allows you to chat with multiple PDF documents using **local AI processing**. You can ask questions about the PDFs using natural language, and the application will provide relevant responses based on the content of the documents. This app utilizes **Ollama** for completely local, private, and free AI processing - no API keys or external services required!

## 🌟 Key Features

- 🔒 **100% Local Processing** - Your documents never leave your computer
- 💰 **Completely Free** - No API costs or usage limits
- 🚀 **Fast Response** - Local AI processing without internet dependency
- 📚 **Multiple PDFs** - Chat with multiple documents simultaneously
- 💬 **Conversation Memory** - Maintains context throughout your session
- 🎨 **Clean UI** - Modern Streamlit interface with chat history

## How It Works

---

![MultiPDF Chat App Diagram](./docs/PDF-LangChain.jpg)

The application follows these steps to provide responses to your questions:

1. **PDF Loading**: The app reads multiple PDF documents and extracts their text content.

2. **Text Chunking**: The extracted text is divided into smaller chunks that can be processed effectively.

3. **Local Embeddings**: The application uses HuggingFace InstructorEmbeddings to generate vector representations locally.

4. **Similarity Matching**: When you ask a question, the app compares it with the text chunks and identifies the most semantically similar ones.

5. **Local AI Response**: The selected chunks are passed to **Ollama (Llama 3.2)**, which generates a response based on the relevant content of the PDFs.

## Prerequisites

---

1. **Install Ollama**: Download from [ollama.ai](https://ollama.ai)
2. **Pull the Model**: `ollama pull llama3.2:latest`
3. **Start Ollama**: `ollama serve`

## Dependencies and Installation

---

To install the MultiPDF Chat App, please follow these steps:

### 1. Install Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai)

### 2. Start Ollama and Download Model

```bash
# Start Ollama server
ollama serve

# In a new terminal, pull the required model
ollama pull llama3.2:latest
```

### 3. Clone and Setup the App

```bash
# Clone the repository
git clone <your-repo-url>
cd ask-multiple-pdfs

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

---

To use the MultiPDF Chat App, follow these steps:

### 1. Start Ollama (if not already running)

```bash
ollama serve
```

### 2. Run the Application

```bash
streamlit run app.py
```

### 3. Use the App

1. **Check Status**: The app will show if Ollama is running (green ✅ or red ❌)
2. **Upload PDFs**: Use the sidebar to upload multiple PDF files
3. **Process Documents**: Click "Process" to analyze your PDFs
4. **Ask Questions**: Type questions about your documents in the chat box
5. **View Responses**: Get AI-powered answers based on your PDF content

## 🔧 Troubleshooting

### Ollama Not Running

If you see "❌ Cannot connect to Ollama":

```bash
ollama serve
```

### Model Missing

If the model isn't found:

```bash
ollama pull llama3.2:latest
```

### Port Issues

Ollama runs on `http://localhost:11434` by default. Make sure this port is available.

3. The application will launch in your default web browser, displaying the user interface.

4. Load multiple PDF documents into the app by following the provided instructions.

5. Ask questions in natural language about the loaded PDFs using the chat interface.

## Contributing

---

This repository is intended for educational purposes and does not accept further contributions. It serves as supporting material for a YouTube tutorial that demonstrates how to build this project. Feel free to utilize and enhance the app based on your own requirements.

## License

---

The MultiPDF Chat App is released under the [MIT License](https://opensource.org/licenses/MIT).
