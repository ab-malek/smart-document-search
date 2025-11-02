import streamlit as st
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from langchain.text_splitter import CharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from htmlTemplates import css, bot_template, user_template
from langchain.llms.base import LLM
from langchain.embeddings.base import Embeddings
from typing import List, Optional, Any, Mapping
import requests
import json
import os


class OllamaLLM(LLM):
    """Custom LLM wrapper for Ollama"""
    
    model_name: str = "llama3.2:latest"
    base_url: str = "http://localhost:11434"
    
    def __init__(self, model_name: str = "llama3.2:latest", base_url: str = "http://localhost:11434", **kwargs):
        super().__init__(**kwargs)
        self.model_name = model_name
        self.base_url = base_url
    
    @property
    def _llm_type(self) -> str:
        return "ollama"
    
    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        try:
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', 'No response generated')
            
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to Ollama. Make sure Ollama is running at http://localhost:11434/"
        except Exception as e:
            return f"Error: {str(e)}"
    
    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        return {"model": self.model_name, "base_url": self.base_url}


class OllamaEmbeddings(Embeddings):
    """Custom Embeddings wrapper for Ollama"""
    
    def __init__(self, model_name: str = "nomic-embed-text:latest", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents"""
        embeddings = []
        for text in texts:
            embedding = self._get_embedding(text)
            if embedding:
                embeddings.append(embedding)
            else:
                # Fallback to zeros if embedding fails
                embeddings.append([0.0] * 768)  # Default dimension
        return embeddings
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query"""
        embedding = self._get_embedding(text)
        return embedding if embedding else [0.0] * 768
    
    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """Get embedding from Ollama API"""
        try:
            url = f"{self.base_url}/api/embeddings"
            payload = {
                "model": self.model_name,
                "prompt": text
            }
            
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result.get('embedding', None)
            
        except Exception as e:
            st.warning(f"Embedding error: {str(e)}")
            return None


def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text


def get_text_chunks(text):
    text_splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=250,
        chunk_overlap=50,
        length_function=len
    )
    chunks = text_splitter.split_text(text)
    return chunks


def get_vectorstore(text_chunks):
    # Use Ollama embeddings with nomic-embed-text model
    try:
        embeddings = OllamaEmbeddings(model_name="nomic-embed-text:latest")
        vectorstore = FAISS.from_texts(texts=text_chunks, embedding=embeddings)
        return vectorstore
    except Exception as e:
        st.error(f"Error creating vector store: {str(e)}")
        st.info("Make sure Ollama is running and you have the nomic-embed-text model: `ollama pull nomic-embed-text`")
        return None


def get_conversation_chain(vectorstore):
    llm = OllamaLLM(model_name="llama3.2:latest", base_url="http://localhost:11434")
    memory = ConversationBufferMemory(
        memory_key='chat_history', return_messages=True)
    conversation_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        memory=memory
    )
    return conversation_chain


def handle_userinput(user_question):
    if st.session_state.conversation is None:
        st.error("Please upload and process PDF files first before asking questions!")
        return
        
    try:
        response = st.session_state.conversation({'question': user_question})
        st.session_state.chat_history = response['chat_history']
                
    except Exception as e:
        st.error(f"Error processing your question: {str(e)}")
        st.info("Please try uploading your PDFs again or check that Ollama is running with the required models.")


def display_chat_history():
    """Display the chat history with newest conversations first"""
    if st.session_state.chat_history is not None:
        # Group messages into pairs (user question + bot response) and reverse the pairs
        # Keep each pair intact but show newest pairs first
        chat_pairs = []
        for i in range(0, len(st.session_state.chat_history), 2):
            if i + 1 < len(st.session_state.chat_history):
                user_msg = st.session_state.chat_history[i]
                bot_msg = st.session_state.chat_history[i + 1]
                chat_pairs.append((user_msg, bot_msg))
        
        # Reverse the pairs so newest conversations appear first
        for user_msg, bot_msg in reversed(chat_pairs):
            st.write(user_template.replace(
                "{{MSG}}", user_msg.content), unsafe_allow_html=True)
            st.write(bot_template.replace(
                "{{MSG}}", bot_msg.content), unsafe_allow_html=True)


def check_ollama_status():
    """Check if Ollama is running and what models are available"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            return True, models
        else:
            return False, f"Ollama responded with status: {response.status_code}"
    except requests.exceptions.ConnectionError:
        return False, "Cannot connect to Ollama. Make sure Ollama is running at http://localhost:11434/"
    except Exception as e:
        return False, f"Error checking Ollama: {str(e)}"


def main():
    load_dotenv()
    st.set_page_config(page_title="Chat with multiple PDFs",
                       page_icon=":books:")
    st.write(css, unsafe_allow_html=True)

    # Check Ollama status
    ollama_running, ollama_info = check_ollama_status()
    
    if ollama_running:
        st.success("✅ Ollama is running!")
        
        # Check if required models are available
        available_models = [model.get('name', '') for model in ollama_info] if isinstance(ollama_info, list) else []
        
        # Show model status
        with st.expander("📊 Model Status", expanded=False):
            llama_available = any('llama3.2:latest' in model for model in available_models)
            nomic_available = any('nomic-embed-text:latest' in model for model in available_models)
            
            if llama_available:
                st.success("✅ Llama 3.2 (Text Generation) - Available")
            else:
                st.error("❌ Llama 3.2 (Text Generation) - Missing")
                st.code("ollama pull llama3.2:latest")
            
            if nomic_available:
                st.success("✅ Nomic Embed Text (Embeddings) - Available")
            else:
                st.error("❌ Nomic Embed Text (Embeddings) - Missing")
                st.code("ollama pull nomic-embed-text:latest")
            
            st.write("**All Available Models:**")
            for model in available_models:
                st.write(f"• {model}")
                
    else:
        st.error(f"❌ {ollama_info}")
        st.info("📝 To start Ollama and install required models:")
        st.code("""
# Start Ollama
ollama serve

# Install required models (in another terminal)
ollama pull llama3.2:latest
ollama pull nomic-embed-text:latest
        """)

    if "conversation" not in st.session_state:
        st.session_state.conversation = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = None

    st.header("Chat with multiple PDFs :books:")
    
    # Show instructions if no PDFs have been processed yet
    if st.session_state.conversation is None:
        st.info("👈 Please upload PDF files using the sidebar and click 'Process' to start chatting!")
    
    user_question = st.text_input("Ask a question about your documents:")
    if user_question:
        handle_userinput(user_question)
    
    # Always display chat history (if it exists)
    display_chat_history()

    with st.sidebar:
        st.subheader("Your documents")
        pdf_docs = st.file_uploader(
            "Upload your PDFs here and click on 'Process'", accept_multiple_files=True)
        if st.button("Process"):
            if pdf_docs:
                with st.spinner("Processing"):
                    try:
                        # get pdf text
                        raw_text = get_pdf_text(pdf_docs)

                        # print("Raw text : " + raw_text)

                        # get the text chunks
                        text_chunks = get_text_chunks(raw_text)

                        # print(text_chunks)

                        # create vector store
                        vectorstore = get_vectorstore(text_chunks)

                        # create conversation chain
                        st.session_state.conversation = get_conversation_chain(
                            vectorstore)
                        
                        st.success("PDFs processed successfully! You can now ask questions.")
                    except Exception as e:
                        st.error(f"Error processing PDFs: {str(e)}")
                        st.info("Please check your files and try again.")
            else:
                st.error("Please upload at least one PDF file before processing.")


if __name__ == '__main__':
    main()
