"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import os
from typing import Dict, Any
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.chat_models.llamacpp import ChatLlamaCpp
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.logging.setup import logger


class ChatHandler:
    """
    A handler class for managing chat interactions using retrieval-augmented generation (RAG). This class
    initializes and loads various models, handles user input, and generates responses based on document retrieval
    and large language model (LLM) predictions.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initializes the ChatHandler class with configuration parameters.

        Args:
            config (Dict[str, Any]): A dictionary containing configuration settings for verbosity, resources, data,
                                    and prompts.
        """
        resources_config = config['resources']

        # Initialize and load models
        self.__initialize_embedding_model(resources_config['embedding'])
        self.__initialize_llm(resources_config['llm'])

        # Prepare data
        data_config = config['data']
        self.__load_documents(data_config['path'])
        self.__split_documents(data_config['splitter'])

        # Initialize rag components
        self.__initialize_retriever(resources_config['vector-store'])
        self.__initialize_prompts(config['prompt'])
        self.__initialize_chain()

    def chat(self, prompt: str, chat_history: list[BaseMessage] | None = None) -> dict:
        """
        Processes a user's input, retrieves relevant documents, generates a response, and logs the conversation.

        Args:
            prompt (str): The user's input query or message.
            chat_history (list): The conversation history.

        Returns:
            dict: A dictionary containing the generated answer and its citations.
        """

        if chat_history is None:
            chat_history = []


        # Invoke Chain using input variables
        response = self._retrieval_chain.invoke({
            "input": prompt,
            "chat_history": chat_history
        })

        # Log user input
        logger.info('User input: %s', prompt)

        retrieved_documents = response.get("context", [])
        citations = []

        for document in retrieved_documents:
            metadata = document.metadata

            citation = {
                "document_id": metadata.get("document_id", "unknown"),
                "filename": metadata.get("filename", "unknown"),
                "page": metadata.get("page")
            }

            if citation not in citations:
                citations.append(citation)

        # Log response
        answer = response.get('answer', '').strip()
        if not answer:
            answer = "I don't know."
        logger.info('Response: %s', answer)

        # Log each retrieved document in the list
        for i, doc in enumerate(retrieved_documents, 1):
            logger.info('Retrieved Document %d: %s', i, doc)

        # Update chat history
        self.__update_chat_history(prompt, answer, chat_history)

        # Return the response
        return {
            "answer": answer,
            "citations": citations
        }

    def __initialize_llm(self, config: Dict[str, Any]) -> None:
        """
        Initializes the large language model (LLM) using the provided configuration.

        Args:
            config (Dict[str, Any]): A dictionary containing configuration settings for the LLM model.
        """
        logger.info('Initializing LLM ...')

        # Model configurations
        model_config = config.get('model')
        model_path = model_config.get('path')
        model_name = model_config.get('name')
        model_path = os.path.join(model_path, model_name)

        # Sampling parameters
        temperature = config.get('temperature')
        max_tokens = config.get('max_tokens')
        n_ctx = config.get('n_ctx', 1024)

        # Backend configurations
        llamacpp_config = config.get('llamacpp')
        use_mmap = llamacpp_config.get('use_mmap')
        n_gpu_layers = llamacpp_config.get('n_gpu_layers')
        n_batch = llamacpp_config.get('n_batch')
        verbose = llamacpp_config.get('verbose')
        streaming = llamacpp_config.get('streaming')

        # Initialize LLM using configurations
        self._llm = self._llm = ChatLlamaCpp(
            model_path=model_path,
            temperature=temperature,
            max_tokens=max_tokens,
            n_ctx=n_ctx,
            use_mmap=use_mmap,
            n_gpu_layers=n_gpu_layers,
            n_batch=n_batch,
            verbose=verbose,
            streaming=streaming
        )

    def __initialize_embedding_model(self, config: Dict[str, Any]) -> None:
        """
        Initializes the embedding model using the provided configuration.

        Args:
            config (Dict[str, Any]): A dictionary containing configuration settings for the embedding model.
        """
        logger.info('Initializing embedding model ...')

        # Model configurations
        model_config = config.get('model')
        model_path = model_config.get('path')
        model_name = model_config.get('name')
        model_path = os.path.join(model_path, model_name)

        # Other configurations
        model_kwargs = {'device': 'cpu', "local_files_only": True}
        encode_kwargs = {'normalize_embeddings': False}

        # Initialize Embedding Model using configurations
        self._embedding_model = HuggingFaceEmbeddings(
            model_name=model_path, 
            model_kwargs=model_kwargs, 
            encode_kwargs=encode_kwargs
        )

    def __load_documents(self, docs_dir: str) -> None:
        """
        Loads documents from the specified directory, specifically PDF files.

        Args:
            docs_dir (str): The directory path containing the documents to load.
        """
        logger.info('Loading documents ...')
        self._docs = []

        # Loop through all files in the specified directory
        for filename in os.listdir(docs_dir):
            if filename.endswith(".pdf"):  # Check if the file is a PDF
                file_path = os.path.join(docs_dir, filename)

                # Load pages of a pdf document using PyPDFLoader
                # Create PDF loader
                loader = PyPDFLoader(file_path)

                # Load document
                documents = loader.load()

                for document in documents:
                    document.metadata["filename"] = filename
                    document.metadata["document_id"] = filename

                # Append to _docs
                self._docs.extend(documents)

        logger.info('Length of loaded documents: %s', len(self._docs))
        logger.info('Sample document: %s', self._docs[0])

    def __split_documents(self, config) -> None:
        """
        Splits the loaded documents into smaller chunks using a recursive text splitter.
        """
        logger.info('Splitting documents ...')
        separators = ["\n\n", "\n", " ", ""]
        chunk_size = config.get('chunk_size', 1000)
        chunk_overlap = config.get('chunk_overlap', 150)
        length_function = len

        # Split documents using RecursiveCharacterTextSplitter
        # Initialize splitter
        self._text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap,
                    separators=separators,
                    length_function=length_function
                )

        # Split documents
        self._docs = self._text_splitter.split_documents(self._docs)

        logger.info('Length of loaded documents [after splitting]: %s', len(self._docs))
        logger.info('Sample document [after splitting]: %s', self._docs[0])

    def ingest_document(self, file_path: str, document_id: str, filename: str) -> int:
        """
        Loads, splits, and adds a PDF document to the existing vector store.

        Args:
            file_path (str): Path to the PDF document.

        Returns:
            int: Number of chunks added to the vector store.
        """

        logger.info("Ingesting document: %s", file_path)

        # Load PDF pages
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        if not documents:
            raise ValueError("The PDF contains no readable pages.")

        # Split documents into chunks
        chunks = self._text_splitter.split_documents(documents)

        if not chunks:
            raise ValueError("No text chunks could be extracted from the PDF.")

        # Attach document metadata to each chunk
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["filename"] = filename

        # Add chunks to the existing FAISS vector store
        self._vector_store.add_documents(chunks)

        # Update the in-memory document collection
        self._docs.extend(chunks)

        logger.info("Successfully added %d chunks.", len(chunks))

        return len(chunks)

    def __initialize_retriever(self, config: Dict[str, Any]) -> None:
        """
        Initializes the retriever from a vector store and embedding model.

        Args:
            config (Dict[str, Any]): Configuration for the vector store, including the number of top-k results.
        """
        logger.info('Initializing retriever ...')
        # Initialize FAISS vector store
        self._vector_store = FAISS.from_documents(
            documents=self._docs,
            embedding=self._embedding_model
        )

        # Use a vectorstore as a retriever
        k = config.get('k', 2)
        self._retriever = self._vector_store.as_retriever(
            search_kwargs={'k': k}
        )

        logger.info('Retriever initialized successfully.')

    def __initialize_prompts(self, config: Dict[str, str]) -> None:
        """
        Initializes the system prompts for different tasks, such as contextualization and question answering.

        Args:
            config (Dict[str, str]): A dictionary containing prompt templates for contextualization and
            question answering.
        """
        logger.info('Initializing prompts ...')
        # Initialize contextualize prompt template using ChatPromptTemplate
        contextualize_system_prompt = config['contextualize']
        self._contextualize_prompt_template = ChatPromptTemplate.from_messages([
            MessagesPlaceholder("chat_history"),
            ("human", contextualize_system_prompt + "\n\nQuestion: {input}")
        ])

        # Initialize question answer prompt template using ChatPromptTemplate
        qa_system_prompt = config['qa']
        self._qa_prompt_template = ChatPromptTemplate.from_messages([
            MessagesPlaceholder("chat_history"),
            ("human", qa_system_prompt + "\n\nQuestion: {input}")
        ])

    def __initialize_chain(self) -> None:
        """
        Initializes the retrieval chain using history-aware retrieval and question answer chain.
        """
        logger.info('Initializing chain ...')
        # Create history aware retriever (Use: create_history_aware_retriever)
        self._history_aware_retriever = create_history_aware_retriever(
            self._llm,
            self._retriever,
            self._contextualize_prompt_template
        )

        # Create question answer chain (Use: create_stuff_documents_chain)
        self._qa_chain = create_stuff_documents_chain(
            self._llm,
            self._qa_prompt_template
        )

        # Create retrieval chain (Use: create_retrieval_chain)
        self._retrieval_chain = create_retrieval_chain(
            self._history_aware_retriever,
            self._qa_chain
        )  

    def __update_chat_history(self, user_input: str, response: str, chat_history: list[BaseMessage]) -> None:
        """
        Updates the provided chat history with the latest user input and response.

        Args:
            user_input (str): The user's input or query.
            response (str): The AI-generated response to the user's input.
            chat_history (list): The conversation history to update.
        """
        chat_history.append(HumanMessage(content=user_input))
        chat_history.append(AIMessage(content=response))


    def search(self, query: str, k: int = 3) -> list[dict]:
        """
        Searches the FAISS vector store for relevant document chunks.

        Args:
            query (str): The user's search query.
            k (int): Maximum number of chunks to retrieve.

        Returns:
            list[dict]: Retrieved chunks and their metadata.
        """

        results = self._vector_store.similarity_search_with_score(
            query,
            k=k
        )

        search_results = []

        for document, score in results:
            metadata = document.metadata

            search_results.append({
                "content": document.page_content,
                "document_id": metadata.get("document_id", "unknown"),
                "filename": metadata.get("filename", "unknown"),
                "page": metadata.get("page"),
                "score": float(score)
            })

        return search_results