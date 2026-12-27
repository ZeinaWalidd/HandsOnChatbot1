# Hands-On Chatbot

## Overview

This project is a Retrieval-Augmented Generation (RAG) based chatbot that manages chat interactions by retrieving
relevant documents and generating responses using a large language model (LLM). Below are the outstanding tasks
identified in the code that need to be completed.

We are mainly going to implement some snippets of code in the `ChatHandler` class.

---

### Tasks:

### General

- [x] **Initialize chat history**  
  In the constructor, ensure the chat history is properly initialized to handle ongoing conversations, by creating an
  empty list for simplicity.

---

### LLM Initialization

- [x] **Initialize LLM using configurations**  
  Complete the initialization of the LlamaCpp-based large language model (LLM) with the configurations provided (e.g.,
  model path, temperature, max tokens, etc.).
    - Resource: https://python.langchain.com/docs/integrations/llms/llamacpp/

---

### Embedding Model Initialization

- [x] **Initialize Embedding Model using configurations**  
  Finalize the embedding model initialization using HuggingFaceEmbeddings with the necessary model path and
  configuration options.
    -
    Resource: https://api.python.langchain.com/en/latest/huggingface/embeddings/langchain_huggingface.embeddings.huggingface.HuggingFaceEmbeddings.html

---

### Document Handling

- [x] **Load pages of a PDF document using PyPDFLoader**  
  In the `__load_documents()` method, make sure the PyPDFLoader properly loads PDF documents from the directory.
    - Resource: https://python.langchain.com/docs/integrations/document_loaders/pypdfloader/

- [x] **Split documents using RecursiveCharacterTextSplitter**  
  Split the loaded documents into manageable chunks using the RecursiveCharacterTextSplitter to improve the quality of
  document retrieval.
    -
    Resource: https://python.langchain.com/v0.1/docs/modules/data_connection/document_transformers/recursive_text_splitter/

---

### Retriever Initialization

- [x] **Initialize vector store**  
  Ensure that the FAISS vector store is correctly initialized with the loaded documents and embedding model. This will
  be used to retrieve relevant documents during conversations.
    - Vector Store: https://python.langchain.com/docs/integrations/vectorstores/faiss/
    - Vector Store as Retriever: https://python.langchain.com/docs/how_to/vectorstore_retriever/

---

## Relevant Links and Resources

For the following tasks the following resources will be useful:

- [**LangChain - Chat History in Question Answering**](https://python.langchain.com/v0.1/docs/use_cases/question_answering/chat_history/)  
  Overview of how to manage and utilize chat history in question-answering use cases with LangChain. It provides
  guidance on handling multi-turn conversations while keeping context from previous interactions.

- [**LangChain - ChatPromptTemplate Documentation **](https://api.python.langchain.com/en/latest/prompts/langchain_core.prompts.chat.ChatPromptTemplate.html)  
  Detailed documentation on the `ChatPromptTemplate` class, explaining how to create structured chat prompts by
  combining history and user inputs in LangChain.

- [**LangChain - create_history_aware_retriever Documentation**](https://api.python.langchain.com/en/latest/chains/langchain.chains.history_aware_retriever.create_history_aware_retriever.html)  
  Information on how to create a history-aware retriever, which is capable of leveraging chat history when fetching
  relevant documents for a conversation.

- [**LangChain - create_stuff_documents_chain Documentation**](https://api.python.langchain.com/en/latest/chains/langchain.chains.combine_documents.stuff.create_stuff_documents_chain.html)  
  Documentation on the `create_stuff_documents_chain` function, which is used to combine documents in a "stuff" format
  for processing during a question-answering task.

- [**LangChain - create_retrieval_chain Documentation**](https://api.python.langchain.com/en/latest/chains/langchain.chains.retrieval.create_retrieval_chain.html)  
  Documentation on the `create_retrieval_chain` function, which helps in setting up a retrieval chain that combines
  various components like retrievers and chains for effective document retrieval and response generation.

---

### Prompts Initialization

- [x] **Initialize contextualize prompt template using ChatPromptTemplate**  
  Use the `ChatPromptTemplate` to initialize the prompt template for the contextualization task (handling the chat
  history and context).

- [x] **Initialize question answer prompt template using ChatPromptTemplate**  
  Similarly, initialize the prompt template for question answering, ensuring that the history and input query are
  correctly integrated.

---

### Chain Initialization

- [ ] **Create history-aware retriever**  
  Use `create_history_aware_retriever()` to implement a retriever that takes chat history into account when retrieving
  documents.

- [ ] **Create question answer chain**  
  Use `create_stuff_documents_chain()` to establish a question-answering chain that processes retrieved documents and
  user queries.

- [ ] **Create retrieval chain**  
  Complete the setup of the retrieval chain using `create_retrieval_chain()` to combine the history-aware retriever and
  the question-answer chain.

---

### Chat Function

- [ ] **Invoke Chain using input variables**  
  In the `chat()` method, ensure the retrieval chain is invoked correctly using the user's input and chat history.

- [ ] **Update chat history**  
  After generating a response, update the chat history with both the user's input and the AI's response.

- [ ] **Return the response**  
  Ensure that the chatbot returns the AI-generated response to the user after processing.
