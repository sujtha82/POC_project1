import sys
import os
import streamlit as st

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# Try to import with error handling
try:
    from app.state import init_state, add_message, get_messages
    from pipelines.query_pipeline import QueryPipeline
except ImportError as e:
    st.error(f"Import error: {e}")
    st.info("Attempting to fix sys.path for internal imports...")
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'app')))
    try:
        from state import init_state, add_message, get_messages
        from pipelines.query_pipeline import QueryPipeline
    except ImportError as e2:
        st.error(f"Secondary import error: {e2}")
        st.error("Please check your dependencies and project structure.")
        st.stop()

# ========
st.set_page_config(page_title="RAG POC", layout="wide")

# Initialize State
init_state()

# Initialize pipeline if not exists
if 'pipeline' not in st.session_state:
    try:
        st.session_state.pipeline = QueryPipeline()
    except Exception as e:
        st.error(f"Failed to initialize pipeline: {e}")
        st.stop()

st.title("Provider Manual RAG Chat")

# Sidebar for controls
with st.sidebar:
    st.header("Settings")
    if st.button("Reset Conversation"):
        st.session_state.messages = []
        st.rerun()

# Display Chat History
for msg in get_messages():
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat Input
if prompt := st.chat_input("Ask a question about the provider manual..."):
    # User message
    add_message("user", prompt)
    with st.chat_message("user"):
        st.markdown(prompt)
        
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = "" 

        try:
            # Get pipeline from session state
            pipeline = st.session_state.pipeline
            
            with st.status("🔍 Searching manual and generating answer...", expanded=True) as status:
                st.write("Fetching context documents...")
                stream, sources = pipeline.run(prompt, stream=True)
                st.write("Generating response...")
                
                # Stream response
                for chunk in stream:
                    # Handle LangChain AIMessageChunk or simple strings
                    if hasattr(chunk, 'content'):
                        content = chunk.content
                    else:
                        content = str(chunk)
                        
                    if content:
                        full_response += content
                        message_placeholder.markdown(full_response + "▌")
                
                status.update(label="✅ Response generated!", state="complete", expanded=False)
            
            message_placeholder.markdown(full_response)
            
            # Show sources
            if sources:
                with st.expander("View Request Sources"):
                    for i, doc in enumerate(sources):
                        # Handle different possible document formats
                        if isinstance(doc, dict):
                            page_num = doc.get('metadata', {}).get('page', 'N/A')
                            content = doc.get('content', str(doc))
                        else:
                            page_num = getattr(doc, 'metadata', {}).get('page', 'N/A')
                            content = getattr(doc, 'page_content', str(doc))
                            
                        st.markdown(f"**Source {i+1} (Page {page_num})**")
                        st.text(content[:500] + "..." if len(content) > 500 else content)
            
            # Save response
            add_message("assistant", full_response)

        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.info("Check terminal for more logs.")
