import time
from langchain_core.prompts import ChatPromptTemplate
from utils.chromadb_client import get_vectorstore
from utils.llm import get_llm
from pipelines.prompt_pipeline import PromptPipeline
from utils.logging import setup_logger

logger = setup_logger(__name__)

class QueryPipeline:
    def __init__(self):
        self.vectorstore = get_vectorstore()
        self.llm = get_llm()
        self.prompt_pipeline = PromptPipeline()

    def run(self, query: str, stream: bool = False):
        logger.info(f"Processing query: {query}")
        

        # Guard against vague / meaningless queries
        if len(query.strip().split()) < 3:
            return (
                "Please ask a more specific question related to the provider manual.",
                []
            )

        # 1. Setup Retriever       
        retriever = self.vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={"k": 10, "fetch_k": 30}          
        )
        logger.info("Invoking retriever...")
        start_time = time.time()
        context_docs = retriever.invoke(query)
        logger.info(f"Retriever finished in {time.time() - start_time:.2f}s")

        # 2. Setup Chain
        # We will use the system prompt content but convert to LangChain Template
        system_prompt_text = self.prompt_pipeline.get_system_prompt()

        
        # 3. Setup Prompt
        system_prompt_text = self.prompt_pipeline.get_system_prompt()
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt_text),
            ("system", "Context: {context}"),
            ("user", "{input}")
        ])
        
        # 4. Format sources
        formatted_sources = []
        for doc in context_docs:
            formatted_sources.append({
                "content": doc.page_content,
                "metadata": doc.metadata
            })

        # Format context for both streaming and non-streaming
        context_text = "\n\n".join([doc.page_content for doc in context_docs])
        messages = prompt.format_messages(context=context_text, input=query)

        if stream:
            # For streaming
            logger.info("Starting LLM stream...")
            return self.llm.stream(messages), formatted_sources
        else:
            # For non-streaming
            logger.info("Invoking LLM...")
            start_time = time.time()
            answer = self.llm.invoke(messages)
            logger.info(f"LLM finished in {time.time() - start_time:.2f}s")
            return answer.content, formatted_sources
