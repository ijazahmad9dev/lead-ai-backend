# 🚀 CustomizeGPT: Complete LangChain & LangGraph Implementation Guide

> A comprehensive walkthrough of how CustomizeGPT implements LangChain and LangGraph for an AI-powered Sales Assistant with streaming, vector search, and state management.

---

## 📚 Table of Contents

1. [Project Overview](#project-overview)
2. [Part 1: Architecture Understanding](#part-1-architecture-understanding)
3. [Part 2: LangGraph Agent Workflow](#part-2-langgraph-agent-workflow)
4. [Part 3: Streaming Implementation](#part-3-streaming-implementation)
5. [Part 4: Vector Store & RAG](#part-4-vector-store--rag)
6. [Part 5: State Management & Checkpointing](#part-5-state-management--checkpointing)
7. [Part 6: Tools Implementation](#part-6-tools-implementation)
8. [Part 7: Custom Features](#part-7-custom-features)
9. [Complete Implementation Flow](#complete-implementation-flow)

---

## Project Overview

### What is CustomizeGPT?

CustomizeGPT is a **FastAPI-based AI Sales Assistant** that provides intelligent responses based on company documents, web data, and LinkedIn information. It uses:

- **LangGraph** for agent orchestration with state persistence
- **Supabase** for vector storage (pgvector)
- **RAG (Retrieval Augmented Generation)** with reranking
- **Streaming responses** with partial state saving
- **Multi-user support** with custom and default knowledge bases
- **Tool calling** (document retrieval, web search, LinkedIn scraping)

### Tech Stack

```python
# Core Framework
FastAPI                    # Web framework
LangChain                  # LLM framework
LangGraph                  # Agent workflow orchestration
LangChain Community        # Additional tools

# Database & Storage
Supabase                   # PostgreSQL + Vector storage (pgvector)
PostgresSaver              # LangGraph checkpointing

# AI/ML
OpenAI (GPT-4)            # Primary LLM
OpenAIEmbeddings          # Vector embeddings
CrossEncoder              # Reranking model

# Tools
DuckDuckGo                # Web search
RapidAPI                  # LinkedIn data
```

### Project Structure

```
CustomizeGPT/
├── main.py                              # FastAPI app entry point
├── app/
│   ├── lifespan.py                      # ⭐ LangGraph checkpointer setup
│   ├── models.py                        # SQLModel database schemas
│   ├── vectorstore.py                   # FAISS vectorstore builder
│   ├── api/
│   │   ├── queries.py                   # ⭐ Main query handlers with streaming
│   │   ├── conversations.py             # Conversation history management
│   │   ├── documents.py                 # Document upload/management
│   │   └── prompts.py                   # Custom prompt management
│   ├── core/
│   │   └── config.py                    # Configuration & Supabase client
│   ├── services/
│   │   ├── llm_service.py              # ⭐ LangGraph workflow builder
│   │   ├── vectorstore_service.py       # ⭐ Supabase vector operations
│   │   ├── tools_service.py             # ⭐ Tool creation for agents
│   │   ├── reranked_service.py          # Cross-encoder reranking
│   │   ├── partial_store.py             # Partial streaming state
│   │   ├── data_loader_service.py       # Document loaders
│   │   └── linkedin_service.py          # LinkedIn API integration
│   └── utils/
│       └── helpers.py                   # System prompts & utilities
└── data/
    └── Sales/                           # Company documents (PDFs)

```

---

## Part 1: Architecture Understanding

### 1.1 How CustomizeGPT Works

```
User Query → FastAPI Endpoint → LangGraph Agent → Tools (RAG/Search/LinkedIn) → Streaming Response
                                      ↓
                              PostgreSQL Checkpointer
                                      ↓
                              Supabase Vector Store
```

**Request Flow:**

1. User sends a query with `conversation_id`, `user_id`, and `model`
2. System loads conversation state from PostgreSQL checkpointer
3. LangGraph agent processes query through workflow:
   - Decides which tools to call (document retrieval, web search, LinkedIn)
   - Executes tools in parallel
   - Generates response using retrieved context
4. Response streams back to user token-by-token
5. Final state saved to checkpointer for conversation continuity

### 1.2 Installation & Setup

```bash
# Clone the repository
git clone https://github.com/strategisthub/sh-ai-assistant.git
cd sh-ai-assistant

# Install dependencies using uv
uv sync

# Or using pip
pip install -r requirements.txt
```

**Key Dependencies:**

```python
# From requirements.txt
langchain==1.0.2
langchain-community==0.4
langchain-core==1.0.1
langchain-openai==1.0.1
langgraph==1.1.5
langgraph-checkpoint-postgres==3.0.2

fastapi==0.120.0
supabase==2.20.0
sentence-transformers==4.7.0
faiss-cpu==1.12.0
```

### 1.3 Environment Configuration

Create `.env` file:

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_API_KEY=your_service_key
SUPABASE_DB_URI=postgresql://user:pass@aws-0-region.pooler.supabase.com:5432/postgres

# OpenAI
OPENAI_API_KEY=sk-...

# LinkedIn API (RapidAPI)
RAPIDAPI_KEY=your_key
RAPIDAPI_HOST=linkedin-data-api.p.rapidapi.com
```

### 1.4 Database Setup

**Core Tables in Supabase:**

```sql
-- Users and authentication
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    name TEXT,
    role TEXT DEFAULT 'user'
);

-- Document storage with vector embeddings
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding vector(1536),  -- OpenAI embeddings
    document_metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create vector similarity search function
CREATE OR REPLACE FUNCTION match_documents(
    query_embedding vector(1536),
    match_count INT DEFAULT 3,
    filter_user_id TEXT DEFAULT NULL
)
RETURNS TABLE (
    id UUID,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        documents.id,
        documents.content,
        documents.document_metadata AS metadata,
        1 - (documents.embedding <=> query_embedding) AS similarity
    FROM documents
    WHERE (filter_user_id IS NULL OR documents.user_id = filter_user_id)
    ORDER BY documents.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- Conversations and messages
CREATE TABLE conversations (
    id TEXT PRIMARY KEY,
    title TEXT DEFAULT 'New Chat',
    "userId" TEXT REFERENCES users(id) ON DELETE CASCADE,
    "createdAt" TIMESTAMP DEFAULT NOW()
);

CREATE TABLE messages (
    id TEXT PRIMARY KEY,
    "conversationId" TEXT REFERENCES conversations(id) ON DELETE CASCADE,
    "userId" TEXT REFERENCES users(id),
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources JSONB,
    "createdAt" TIMESTAMP DEFAULT NOW()
);

-- Custom prompts
CREATE TABLE prompts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
    name TEXT,
    prompt TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    "createdAt" TIMESTAMP DEFAULT NOW()
);

-- LangGraph checkpoints (created automatically by AsyncPostgresSaver)
-- These tables store conversation state for LangGraph
```

### 1.5 Starting the Application

```bash
# Development mode
uvicorn main:app --reload --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Part 2: LangGraph Agent Workflow

### 2.1 Understanding the Agent Architecture

**File:** `app/services/llm_service.py`

CustomizeGPT uses LangGraph to create an agent that can:

- Use multiple tools (document retrieval, web search, LinkedIn)
- Execute tools in parallel for speed
- Loop back if more information is needed
- Save state across conversation turns

**The Workflow Graph:**

```
START → Agent (decides tools) → Tools (parallel execution) → Agent (synthesizes) → END
          ↑                                                        ↓
          └────────────── Loop if more tools needed ──────────────┘
```

### 2.2 Building the LangGraph Workflow

**Complete implementation from `llm_service.py`:**

```python
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
import concurrent.futures

def build_workflow(tools, system_prompt, checkpointer, model_name: str):
    """
    Build LangGraph workflow with parallel tool execution

    Args:
        tools: List of tools (retrieve_documents, DuckDuckGo, LinkedIn)
        system_prompt: System prompt for the agent
        checkpointer: PostgreSQL checkpointer for state persistence
        model_name: Model to use (gpt-4, gpt-4o, etc.)
    """

    # Step 1: Create LLM with tool binding
    model = ChatOpenAI(
        model=model_name,
        temperature=0
    ).bind_tools(tools)  # Bind tools so model can call them

    # Step 2: Define parallel tool execution node
    def parallel_tool_node(state: MessagesState):
        """Execute all tool calls in parallel for speed"""
        last_message = state["messages"][-1]

        if not last_message.tool_calls:
            return {"messages": []}

        tool_results = []

        # Execute all tools in parallel using ThreadPoolExecutor
        with concurrent.futures.ThreadPoolExecutor(
            max_workers=len(last_message.tool_calls)
        ) as executor:
            futures = {}

            # Submit all tool calls
            for tool_call in last_message.tool_calls:
                tool_name = tool_call["name"]
                tool_input = tool_call["args"]
                tool = next((t for t in tools if t.name == tool_name), None)

                if tool:
                    futures[executor.submit(tool.run, tool_input)] = tool_call

            # Collect results as they complete
            for future in concurrent.futures.as_completed(futures):
                tool_call = futures[future]
                try:
                    result = future.result()
                    tool_results.append(
                        ToolMessage(
                            content=result,
                            tool_call_id=tool_call["id"],
                            name=tool_call["name"]
                        )
                    )
                except Exception as e:
                    tool_results.append(
                        ToolMessage(
                            content=f"Error: {str(e)}",
                            tool_call_id=tool_call["id"],
                            name=tool_call["name"]
                        )
                    )

        return {"messages": tool_results}

    # Step 3: Define agent node
    def agent(state: MessagesState):
        """Agent decides what to do next"""
        # Prepend system prompt to messages
        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        response = model.invoke(messages)
        return {"messages": [response]}

    # Step 4: Define routing logic
    def should_continue(state: MessagesState):
        """Decide whether to continue to tools or end"""
        last = state["messages"][-1]

        # If AI called tools, go to tools node
        if last.tool_calls:
            return "tools"

        # Otherwise, end
        return END

    # Step 5: Build the graph
    workflow = StateGraph(MessagesState)

    # Add nodes
    workflow.add_node("agent", agent)
    workflow.add_node("tools", parallel_tool_node)

    # Set entry point
    workflow.add_edge(START, "agent")

    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,  # Function that decides next step
        {
            "tools": "tools",  # If tools needed, go to tools
            END: END           # Otherwise end
        }
    )

    # After tools, always go back to agent
    workflow.add_edge("tools", "agent")

    # Step 6: Compile with checkpointer
    app = workflow.compile(checkpointer=checkpointer)

    return app
```

### 2.3 Key Concepts Explained

**MessagesState:**

```python
# LangGraph's built-in state that manages a list of messages
# Automatically appends new messages to the list
class MessagesState(TypedDict):
    messages: Annotated[list, add_messages]
```

**Tool Binding:**

```python
# .bind_tools() tells the model which tools are available
model = ChatOpenAI(model="gpt-4").bind_tools(tools)

# Model can then generate tool_calls in its response:
# AIMessage(content="", tool_calls=[
#     {"name": "retrieve_documents", "args": {"query": "..."}}
# ])
```

**Parallel Execution:**

```python
# Instead of calling tools sequentially:
for tool_call in tool_calls:
    result = tool.run(tool_call["args"])  # Slow!

# We use ThreadPoolExecutor for parallel execution:
with ThreadPoolExecutor() as executor:
    futures = [executor.submit(tool.run, args) for ...]
    results = [future.result() for future in as_completed(futures)]
# Much faster! 🚀
```

### 2.4 Using the Workflow

**File:** `app/api/queries.py`

```python
async def handle_query(request: QueryRequest):
    """Handle user query with LangGraph agent"""

    # Step 1: Get system prompt
    active_prompt_data = get_active_prompt(request.user_id)
    system_prompt = active_prompt_data.get("active_prompt", {}).get(
        "prompt",
        DEFAULT_SYSTEM_PROMPT
    )

    # Step 2: Create tools based on KB type
    use_user_kb = request.kb_type == "custom"
    tools = create_retriever_tool(
        user_id=request.user_id,
        force_user_kb=use_user_kb
    )
    tools.append(search_google_tool())  # Add web search
    tools.append(linkedin_tool())       # Add LinkedIn tool

    # Step 3: Build workflow
    graph = build_workflow(
        tools=tools,
        system_prompt=system_prompt,
        checkpointer=checkpointer,  # From lifespan.py
        model=request.model         # "gpt-4", "gpt-4o", etc.
    )

    # Step 4: Configure with conversation ID for state persistence
    config = {"configurable": {"thread_id": request.conversation_id}}

    # Step 5: Invoke the graph
    result = graph.invoke(
        {"messages": [request.query]},
        config=config
    )

    # Step 6: Extract response and sources
    messages = result["messages"]
    final_ai_msg = ""
    sources = []

    for msg in messages:
        if msg.__class__.__name__ == "AIMessage":
            final_ai_msg = msg.content

        # Extract sources from tool messages
        if msg.__class__.__name__ == "ToolMessage" and use_user_kb:
            if hasattr(msg, "artifact") and msg.artifact:
                for item in msg.artifact:
                    sources.append({
                        "source": item["metadata"].get("source"),
                        "content": item["page_content"],
                        "rerank_score": item.get("rerank_score")
                    })

    return {
        "response": final_ai_msg,
        "sources": sources,
        "message_id": msg.id
    }
```

---

## Part 3: Streaming Implementation

### 3.1 Why Streaming in CustomizeGPT?

Streaming makes tthe user experience feel **much faster** by showing responses as they're generated:

- Tokens appear word-by-word like ChatGPT
- Users see progress immediately
- Can cancel if the response goes wrong
- Better perceived performance

### 3.2 Streaming Architecture

**Challenge:** LangGraph's state must be persisted, but streaming doesn't automatically save partial responses if the user cancels.

**CustomizeGPT's Solution:**

1. Stream tokens as they arrive
2. Build up partial response in memory
3. If stream completes: persist to checkpointer
4. If stream cancelled: save partial to in-memory store
5. Next request: restore partial before processing

### 3.3 The Partial State Store

**File:** `app/services/partial_store.py`

```python
# In-memory store for partial streaming responses
_store = {}

async def save_partial(conversation_id: str, partial_content: str):
    """Save partial response when stream is cancelled"""
    _store[conversation_id] = partial_content
    print(f"[partial_store] Saved {len(partial_content)} chars for {conversation_id}")

async def get_partial(conversation_id: str) -> str | None:
    """Get partial response if exists"""
    return _store.get(conversation_id)

async def delete_partial(conversation_id: str):
    """Delete partial response after restoring"""
    if conversation_id in _store:
        del _store[conversation_id]
        print(f"[partial_store] Deleted partial for {conversation_id}")
```

### 3.4 Complete Streaming Implementation

**File:** `app/api/queries.py`

```python
from fastapi.responses import StreamingResponse
import asyncio
import json

async def handle_query_stream(request: QueryRequest):
    """Stream responses with partial state management"""

    # Thresholds for saving partials
    PARTIAL_CHAR_THRESHOLD = 512  # Save if > 512 chars accumulated
    PARTIAL_TIME_THRESHOLD = 3.0  # Save if > 3 seconds elapsed

    async def event_generator():
        """Generate Server-Sent Events (SSE) stream"""

        try:
            # Step 1: Restore any partial from previous cancelled stream
            await _restore_partial_if_exists(graph, config, request.conversation_id)

            # Step 2: Get system prompt and tools
            active_prompt_data = get_active_prompt(request.user_id)
            system_prompt = active_prompt_data.get("active_prompt", {}).get(
                "prompt",
                DEFAULT_SYSTEM_PROMPT
            )

            use_user_kb = request.kb_type == "custom"
            tools = create_retriever_tool(
                user_id=request.user_id,
                force_user_kb=use_user_kb
            )
            tools.append(search_google_tool())
            tools.append(linkedin_tool())

            # Step 3: Build workflow
            graph = build_workflow(
                tools=tools,
                system_prompt=system_prompt,
                checkpointer=checkpointer,
                model=request.model
            )

            config = {"configurable": {"thread_id": request.conversation_id}}

            # Step 4: Stream the graph execution
            accumulated = ""
            message_id = None
            sources = []
            last_partial_save_time = time.time()

            # Stream events from LangGraph
            async for event in graph.astream(
                {"messages": [request.query]},
                config=config,
                stream_mode="messages"  # Stream individual messages
            ):
                # Extract message from event
                message = event[0] if isinstance(event, tuple) else event

                # Handle AI message chunks (streaming tokens)
                if message.__class__.__name__ == "AIMessageChunk":
                    chunk = message.content

                    if chunk:
                        # Send chunk to client
                        yield f"data: {json.dumps({'type': 'token', 'content': chunk})}\n\n"
                        accumulated += chunk

                        # Periodically save partial state
                        elapsed = time.time() - last_partial_save_time
                        if (len(accumulated) >= PARTIAL_CHAR_THRESHOLD and
                            elapsed >= PARTIAL_TIME_THRESHOLD):

                            await save_partial(request.conversation_id, accumulated)
                            last_partial_save_time = time.time()

                    message_id = message.id

                # Handle tool messages (sources)
                elif message.__class__.__name__ == "ToolMessage" and use_user_kb:
                    if hasattr(message, "artifact") and message.artifact:
                        for item in message.artifact:
                            sources.append({
                                "source": item["metadata"].get("source"),
                                "content": item["page_content"],
                                "rerank_score": item.get("rerank_score")
                            })

            # Step 5: Stream completed successfully
            # Clear any partial
            await delete_partial(request.conversation_id)

            # Persist final message to checkpointer
            if accumulated and message_id:
                await _persist_final(graph, config, accumulated, message_id)

            # Send sources
            if sources:
                unique_sources = {s["source"]: s for s in sources}
                sorted_sources = sorted(
                    unique_sources.values(),
                    key=lambda x: x.get("rerank_score", 0),
                    reverse=True
                )
                yield f"data: {json.dumps({'type': 'sources', 'sources': sorted_sources})}\n\n"

            # Send completion event
            yield f"data: {json.dumps({'type': 'done', 'message_id': message_id})}\n\n"

        except asyncio.CancelledError:
            # Stream was cancelled by client
            print(f"[stream] Cancelled, saving partial state...")

            if accumulated:
                await save_partial(request.conversation_id, accumulated)

            raise  # Re-raise to properly close stream

        except Exception as e:
            # Stream error
            print(f"[stream] Error: {e}")
            traceback.print_exc()

            error_msg = {"type": "error", "error": str(e)}
            yield f"data: {json.dumps(error_msg)}\n\n"

    # Return streaming response
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )


async def _persist_final(graph, config, content: str, message_id: str):
    """Persist final AI message to checkpointer"""
    try:
        print(f"[persist] Writing final message {message_id}...")
        await asyncio.shield(
            graph.aupdate_state(
                config,
                {"messages": [AIMessage(content=content, id=message_id)]}
            )
        )
        print(f"[persist] Done for {message_id}")
    except Exception as e:
        print(f"[persist] Error: {e}")


async def _restore_partial_if_exists(graph, config, conversation_id: str):
    """Restore partial response from cancelled stream"""
    partial = await get_partial(conversation_id)

    if partial:
        print(f"[restore] Found partial for {conversation_id}, restoring...")
        try:
            restore_id = "lc_run--" + str(uuid.uuid4())
            await graph.aupdate_state(
                config,
                {"messages": [AIMessage(content=partial, id=restore_id)]}
            )
            await delete_partial(conversation_id)
            print(f"[restore] Partial restored successfully")
        except Exception as e:
            print(f"[restore] Failed to restore: {e}")
            await delete_partial(conversation_id)
```

### 3.5 Frontend Integration

**JavaScript client code:**

```javascript
async function streamQuery(query, conversationId) {
  const response = await fetch("/query/stream", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      query: query,
      user_id: userId,
      conversation_id: conversationId,
      model: "gpt-4",
      kb_type: "custom",
    }),
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let accumulatedResponse = "";

  while (true) {
    const { done, value } = await reader.read();

    if (done) break;

    // Decode chunk
    const chunk = decoder.decode(value, { stream: true });
    const lines = chunk.split("\n");

    for (const line of lines) {
      if (line.startsWith("data: ")) {
        const jsonStr = line.slice(6);

        try {
          const data = JSON.parse(jsonStr);

          if (data.type === "token") {
            // Append token to UI
            accumulatedResponse += data.content;
            updateMessageInUI(conversationId, accumulatedResponse);
          } else if (data.type === "sources") {
            // Display sources
            displaySources(data.sources);
          } else if (data.type === "done") {
            console.log("Stream complete");
          } else if (data.type === "error") {
            console.error("Stream error:", data.error);
          }
        } catch (e) {
          console.error("Parse error:", e);
        }
      }
    }
  }
}
```

### 3.6 Key Streaming Concepts

**Server-Sent Events (SSE):**

```python
# SSE format: "data: <json>\n\n"
yield f"data: {json.dumps({'type': 'token', 'content': 'Hello'})}\n\n"

# Client receives events in real-time
# Connection stays open until stream ends
```

**Stream Modes in LangGraph:**

```python
# Different ways to stream LangGraph execution:

# 1. Stream full state updates
async for state in graph.astream(inputs, stream_mode="values"):
    print(state["messages"])  # Full message list each time

# 2. Stream individual messages (CustomizeGPT uses this)
async for message in graph.astream(inputs, stream_mode="messages"):
    if isinstance(message, AIMessageChunk):
        print(message.content)  # Individual tokens!

# 3. Stream updates (deltas only)
async for update in graph.astream(inputs, stream_mode="updates"):
    print(update)  # Only changed parts
```

**Async Shield for Persistence:**

```python
# Shield prevents cancellation from interrupting critical operations
await asyncio.shield(
    graph.aupdate_state(config, {"messages": [...]})
)

# Even if client cancels stream, state update completes
```

---

## Part 4: Vector Store & RAG

### 4.1 RAG (Retrieval Augmented Generation)

CustomizeGPT uses **Supabase with pgvector** for storing and searching company documents.

**Why RAG?**

- AI knows about your company's specific information
- Answers are grounded in actual documents
- Can cite sources
- Up-to-date information (just upload new docs)

### 4.2 Supabase Vector Store Setup

**File:** `app/core/config.py`

```python
import os
from supabase import create_client
from langchain_openai import OpenAIEmbeddings
from sentence_transformers import CrossEncoder
from dotenv import load_dotenv

load_dotenv()

# Initialize Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_API_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# Initialize embeddings
embeddings = OpenAIEmbeddings()  # 1536-dimensional vectors

# Initialize reranking model
cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
```

### 4.3 Document Loading

**File:** `app/services/data_loader_service.py`

```python
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from pathlib import Path

def load_pdfs_from_directory(directory_path: str):
    """Load all PDFs from directory recursively"""
    docs = []

    # Helper to clean null bytes
    def clean_value(v):
        if v is None:
            return v
        return str(v).replace("\u0000", "")

    for pdf_file in Path(directory_path).rglob("*.pdf"):
        try:
            print(f"Reading data from: {pdf_file}")
            loader = PyPDFLoader(str(pdf_file))
            pages = loader.load()

            # Clean null bytes from content and metadata
            cleaned_pages = []
            for p in pages:
                p.page_content = clean_value(p.page_content)
                p.metadata = {k: clean_value(v) for k, v in p.metadata.items()}
                cleaned_pages.append(p)

            docs.extend(cleaned_pages)

        except Exception as e:
            print(f"Error loading {pdf_file}: {e}")

    return docs


def read_uploaded_file(file_path: str):
    """Read PDF, DOCX, or TXT file"""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        loader = PyPDFLoader(str(path))
    elif extension == ".docx":
        loader = Docx2txtLoader(str(path))
    elif extension == ".txt":
        loader = TextLoader(str(path))
    else:
        raise ValueError(f"Unsupported file extension: {extension}")

    docs = loader.load()
    return "\n".join([doc.page_content for doc in docs])
```

### 4.4 Creating Vector Store

**File:** `app/services/vectorstore_service.py`

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import SupabaseVectorStore
from app.core.config import supabase, embeddings

def create_or_load_vectorstore(docs=None, user_id: str = None):
    """
    Create or load vectorstore
    - user_id = None → default/shared KB
    - user_id = str → user-specific KB
    """
    table_name = "documents"

    if docs:
        # Step 1: Split documents into chunks
        print("Splitting docs...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=200,    # Small chunks for precise retrieval
            chunk_overlap=50   # Some overlap to maintain context
        )
        chunks = text_splitter.split_documents(docs)

        # Step 2: Add user_id to metadata
        for chunk in chunks:
            chunk.metadata["user_id"] = user_id  # None for shared KB

        # Step 3: Prepare data for Supabase insertion
        print("Preparing rows for insertion...")
        rows_to_insert = []
        for chunk in chunks:
            # Generate embedding
            embedding = embeddings.embed_documents([chunk.page_content])[0]

            rows_to_insert.append({
                "content": chunk.page_content,
                "metadata": chunk.metadata,
                "embedding": embedding,  # 1536-dim vector
                "user_id": user_id
            })

        # Step 4: Batch insert to Supabase
        print(f"Inserting {len(chunks)} documents into Supabase...")
        res = supabase.table(table_name).insert(rows_to_insert).execute()

        print(f"✅ Inserted {len(chunks)} documents for user_id={user_id}")

        # Create vectorstore from inserted documents
        vectorstore = SupabaseVectorStore(
            embedding=embeddings,
            client=supabase,
            table_name=table_name,
        )

    else:
        # Just load existing vectorstore
        vectorstore = SupabaseVectorStore(
            embedding=embeddings,
            client=supabase,
            table_name=table_name,
        )
        print("Loaded existing Supabase vector store.")

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}  # Return top 3 results
    )
```

### 4.5 Vector Search with RPC Function

For better control, CustomizeGPT uses a custom Supabase RPC function:

**File:** `app/services/tools_service.py`

```python
def create_retriever_tool(user_id: str = None, force_user_kb: bool = False):
    """
    Create retriever tool for specific user or default KB
    """
    use_user_kb = False
    filter_user_id = None

    if force_user_kb and user_id:
        use_user_kb = check_user_has_documents(user_id)
        filter_user_id = user_id

    if not force_user_kb:
        user_id = get_admin_user_id()
        filter_user_id = user_id

    @tool(response_format="content_and_artifact")
    def retrieve_documents(query: str):
        """Retrieve relevant documents from Supabase vector database."""

        # Step 1: Generate query embedding
        query_embedding = embeddings.embed_query(query)

        # Step 2: Call custom RPC function
        start_retrieval = time.time()
        response = supabase.rpc(
            "match_documents",
            {
                "query_embedding": query_embedding,
                "match_count": 3,
                "filter_user_id": filter_user_id
            }
        ).execute()
        end_retrieval = time.time()
        print(f"Vector retrieval took: {end_retrieval - start_retrieval:.4f}s")

        if not response.data:
            return "No matching documents found.", []

        # Step 3: Format results
        docs = [
            {
                "page_content": doc["content"],
                "metadata": doc["metadata"],
                "similarity": doc["similarity"]
            }
            for doc in response.data
        ]

        # Step 4: Rerank with cross-encoder
        reranked = rerank_with_cross_encoder(query, docs)
        top_docs = reranked[:2]  # Take top 2 after reranking

        # Step 5: Serialize for LLM
        serialized = "\n\n".join(
            f"Rerank Score: {d['rerank_score']:.3f}\n"
            f"Source: {d['metadata']}\n"
            f"Content: {d['page_content']}"
            for d in top_docs
        )

        return serialized, top_docs

    return [retrieve_documents]
```

### 4.6 Reranking for Better Results

**File:** `app/services/reranked_service.py`

```python
from app.core.config import cross_encoder
import time

def rerank_with_cross_encoder(query, docs):
    """Re-rank documents using cross-encoder for better relevance"""
    start_rerank = time.time()
    print("Re-Ranking the results...")

    # Create query-document pairs
    pairs = [(query, d["page_content"]) for d in docs]

    # Score each pair
    scores = cross_encoder.predict(pairs)

    # Add scores to documents
    ranked = [
        {**doc, "rerank_score": float(score)}
        for doc, score in zip(docs, scores)
    ]

    # Sort by rerank score (highest first)
    ranked.sort(key=lambda x: x["rerank_score"], reverse=True)

    end_rerank = time.time()
    print(f"Reranking took: {end_rerank - start_rerank:.4f}s")

    return ranked
```

**Why Reranking?**

```
Vector Search:        Cross-Encoder Reranking:
  Fast but            Slower but much more
  approximate         accurate
       ↓                       ↓
  Get top 10      →      Rerank to top 2
  similar docs         most relevant docs
```

### 4.7 Complete RAG Flow

```
1. User asks: "What services does the company offer?"
                        ↓
2. Generate embedding: [0.123, -0.456, ...] (1536 dims)
                        ↓
3. Vector search: Find 3 similar chunks using cosine similarity
                        ↓
4. Rerank: Use cross-encoder to score query-doc pairs
                        ↓
5. Top 2 docs: Pass to LLM as context
                        ↓
6. LLM generates answer using retrieved context
                        ↓
7. Return answer + sources to user
```

---

## Part 5: State Management & Checkpointing

### 5.1 Why LangGraph Checkpointing?

LangGraph checkpointing saves conversation state to a database so:

- Conversations persist across requests
- Agent can remember previous turns
- State survives server restarts
- Multi-turn conversations work seamlessly

**Without checkpointing:**

```
User: "What services do you offer?" → AI: "We offer X, Y, Z"
User: "Tell me more about X"       → AI: "What's X?" ❌ (no memory)
```

**With checkpointing:**

```
User: "What services do you offer?" → AI: "We offer X, Y, Z"
User: "Tell me more about X"       → AI: "X is..." ✅ (remembers context)
```

### 5.2 PostgreSQL Checkpointer Setup

**File:** `app/lifespan.py`

```python
from contextlib import asynccontextmanager
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool
from app.core.config import SUPABASE_DB_URI

# Global pool and checkpointer
pool = None
checkpointer = None

@asynccontextmanager
async def lifespan(app):
    """FastAPI lifespan context manager"""
    global pool, checkpointer

    # Create async connection pool
    async with AsyncConnectionPool(
        conninfo=SUPABASE_DB_URI,
        max_size=20  # Connection pool size
    ) as p:
        pool = p

        # Initialize async checkpointer
        checkpointer = AsyncPostgresSaver(pool)

        # Create tables if they don't exist
        await checkpointer.setup()

        print("✅ LangGraph checkpointer initialized")

        yield  # App runs here

    # Cleanup happens automatically when context exits
    print("Checkpointer closed")
```

**Usage in main.py:**

```python
from fastapi import FastAPI
from app.lifespan import lifespan

app = FastAPI(
    title="Strategisthub Email Assistant API",
    lifespan=lifespan  # Initialize checkpointer on startup
)
```

### 5.3 Database Tables Created

When `checkpointer.setup()` runs, it creates these tables:

```sql
-- Checkpoint storage
CREATE TABLE checkpoints (
    thread_id TEXT NOT NULL,
    checkpoint_NS TEXT NOT NULL DEFAULT '',
    checkpoint_id TEXT NOT NULL,
    parent_checkpoint_id TEXT,
    type TEXT,
    checkpoint JSONB NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    PRIMARY KEY (thread_id, checkpoint_NS, checkpoint_id)
);

-- Write operations log
CREATE TABLE checkpoint_writes (
    thread_id TEXT NOT NULL,
    checkpoint_NS TEXT NOT NULL DEFAULT '',
    checkpoint_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    idx INTEGER NOT NULL,
    channel TEXT NOT NULL,
    type TEXT,
    value JSONB,
    PRIMARY KEY (thread_id, checkpoint_NS, checkpoint_id, task_id, idx)
);
```

### 5.4 Using Thread IDs

**Thread ID** = Conversation ID. Each conversation has a unique thread_id:

```python
# In queries.py
async def handle_query(request: QueryRequest):
    # Build graph with checkpointer
    graph = build_workflow(tools, system_prompt, checkpointer, request.model)

    # Configure with thread_id (conversation_id)
    config = {
        "configurable": {
            "thread_id": request.conversation_id  # Ties messages to conversation
        }
    }

    # Invoke - state is automatically saved
    result = graph.invoke(
        {"messages": [request.query]},
        config=config
    )
```

**How it works:**

1. User1 conversation: `thread_id = "conv_123"`
2. User2 conversation: `thread_id = "conv_456"`
3. Each has independent state in database
4. Agent loads correct history automatically

### 5.5 Manual State Updates

Sometimes you need to manually update state:

```python
# In streaming (queries.py)
async def _persist_final(graph, config, content: str, message_id: str):
    """Manually save final AI message after streaming completes"""
    await asyncio.shield(
        graph.aupdate_state(
            config,
            {"messages": [AIMessage(content=content, id=message_id)]}
        )
    )
```

---

## Part 6: Tools Implementation

### 6.1 What are Tools in LangGraph?

Tools are functions the AI agent can call to get information or perform actions:

- **retrieve_documents**: Search company knowledge base
- **DuckDuckGo**: Web search for current information
- **linkedin_tool**: Fetch LinkedIn profile data

**Agent decides when to use which tool!**

### 6.2 Document Retrieval Tool

**File:** `app/services/tools_service.py`

```python
from langchain.tools import tool

@tool(response_format="content_and_artifact")
def retrieve_documents(query: str):
    """
    Retrieve relevant documents from Supabase vector database.

    Use this tool when you need information about:
    - Company services and offerings
    - Team members and expertise
    - Case studies and past projects
    - Company policies and procedures
    """

    # Generate embedding for query
    query_embedding = embeddings.embed_query(query)

    # Call Supabase RPC function
    response = supabase.rpc(
        "match_documents",
        {
            "query_embedding": query_embedding,
            "match_count": 3,
            "filter_user_id": filter_user_id
        }
    ).execute()

    if not response.data:
        return "No matching documents found.", []

    # Format documents
    docs = [
        {
            "page_content": doc["content"],
            "metadata": doc["metadata"],
            "similarity": doc["similarity"]
        }
        for doc in response.data
    ]

    # Rerank for better relevance
    reranked = rerank_with_cross_encoder(query, docs)
    top_docs = reranked[:2]

    # Serialize for LLM
    serialized = "\\n\\n".join(
        f"Rerank Score: {d['rerank_score']:.3f}\\n"
        f"Source: {d['metadata']}\\n"
        f"Content: {d['page_content']}"
        for d in top_docs
    )

    # Return both serialized (for LLM) and structured (for sources)
    return serialized, top_docs
```

**Key Points:**

1. `@tool` decorator makes it a LangChain tool
2. `response_format="content_and_artifact"` returns both text and structured data
3. Tool docstring helps LLM understand when to use it
4. Returns tuple: (text_for_llm, structured_data)

### 6.3 Web Search Tool

```python
from langchain_community.tools import DuckDuckGoSearchRun

def search_google_tool():
    """Create web search tool"""
    return DuckDuckGoSearchRun()

# Usage by agent:
# When user asks: "What's the latest news about AI?"
# Agent calls: search_google_tool().run("latest AI news")
# Returns: Web search results
```

### 6.4 LinkedIn Scraping Tool

**File:** `app/services/linkedin_service.py`

```python
from langchain.tools import tool
import requests
from app.core.config import RAPIDAPI_KEY, RAPIDAPI_HOST

@tool
def fetch_linkedin_data(linkedin_url: str) -> str:
    """
    Fetch LinkedIn profile data including bio, skills, experience.

    Use this tool when you need to research a person's:
    - Professional background
    - Skills and expertise
    - Work experience
    - Education

    Args:
        linkedin_url: Full LinkedIn profile URL
    """

    try:
        # Call RapidAPI LinkedIn endpoint
        response = requests.get(
            f"https://{RAPIDAPI_HOST}/get-profile-data-by-url",
            headers={
                "X-RapidAPI-Key": RAPIDAPI_KEY,
                "X-RapidAPI-Host": RAPIDAPI_HOST
            },
            params={"url": linkedin_url}
        )

        if response.status_code == 200:
            data = response.json()

            # Extract relevant info
            name = data.get("name", "Unknown")
            headline = data.get("headline", "")
            summary = data.get("summary", "")
            skills = data.get("skills", [])

            # Format for LLM
            result = f"""
LinkedIn Profile: {name}
Headline: {headline}

Summary:
{summary}

Skills: {', '.join(skills[:10])}
"""
            return result

        else:
            return f"Failed to fetch LinkedIn data: {response.status_code}"

    except Exception as e:
        return f"Error fetching LinkedIn data: {str(e)}"


# Create tool instance
linkedin_tool = fetch_linkedin_data
```

### 6.5 Tools in Action

**Example conversation:**

```
User: "What services does the company offer for startup clients?"

Agent thinking:
  1. I need company information
  2. I'll use retrieve_documents tool
  3. Call: retrieve_documents("company services for startups")
  4. Get results with sources
  5. Synthesize answer

Agent: "Based on our company documents, we offer..."
Sources: [case_study_startup.pdf, services_overview.pdf]
```

**Another example:**

```
User: "Research John Doe from LinkedIn: linkedin.com/in/johndoe"

Agent thinking:
  1. User wants LinkedIn profile info
  2. linkedin_url is provided
  3. I'll use fetch_linkedin_data tool
  4. Call: fetch_linkedin_data("linkedin.com/in/johndoe")
  5. Got profile data
  6. Summarize relevantly

Agent: "John Doe is a Senior Software Engineer with 10 years of experience..."
```

---

## Part 7: Custom Features

### 7.1 Custom Prompts Management

**Users can customize the agent's behavior with custom prompts:**

**File:** `app/services/vectorstore_service.py`

```python
def add_prompt(name: str, prompt: str, user_id: str):
    """Add custom prompt for user"""

    # Check if prompt with this name exists
    existing = (
        supabase.table("prompts")
        .select("id")
        .eq("name", name)
        .eq("user_id", user_id)
        .execute()
    )

    if existing.data:
        raise ValueError(f"Prompt '{name}' already exists")

    # Insert new prompt
    supabase.table("prompts").insert({
        "user_id": user_id,
        "name": name,
        "prompt": prompt,
        "is_active": False  # Not active by default
    }).execute()


def activate_prompt(prompt_id: str, user_id: str):
    """Activate a prompt (deactivate others)"""

    # Deactivate all prompts for user
    supabase.table("prompts")\\
        .update({"is_active": False})\\
        .eq("user_id", user_id)\\
        .execute()

    # Activate selected prompt
    supabase.table("prompts")\\
        .update({"is_active": True})\\
        .eq("id", prompt_id)\\
        .eq("user_id", user_id)\\
        .execute()


def get_active_prompt(user_id: str):
    """Get active prompt for user"""

    result = (
        supabase.table("prompts")
        .select("*")
        .eq("user_id", user_id)
        .eq("is_active", True)
        .execute()
    )

    if result.data:
        return {
            "active_prompt": result.data[0],
            "has_active": True
        }

    return {
        "active_prompt": {"prompt": DEFAULT_SYSTEM_PROMPT},
        "has_active": False
    }
```

### 7.2 Token Usage Tracking

**Track costs per user:**

```python
def log_model_usage(user_id: str, model: str, input_tokens: int,
                    output_tokens: int, query: str, response: str):
    """Log model usage for billing/analytics"""

    supabase.table("model_usage").insert({
        "user_id": user_id,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "query": query,
        "response": response,
        "timestamp": datetime.now().isoformat()
    }).execute()
```

### 7.3 Multi-KB Support

**Users can have personal + shared knowledge bases:**

```python
def create_retriever_tool(user_id: str, force_user_kb: bool = False):
    """
    force_user_kb=True  → Use user's personal documents
    force_user_kb=False → Use default/admin KB
    """

    if force_user_kb:
        # Check if user has documents
        has_docs = check_user_has_documents(user_id)
        filter_user_id = user_id if has_docs else get_admin_user_id()
    else:
        # Use default KB
        filter_user_id = get_admin_user_id()

    # Tool uses this filter_user_id in RPC call
    ...
```

### 7.4 Lead Source Handling

**Special handling for email vs LinkedIn leads:**

```python
async def handle_query(request: QueryRequest):
    # If from email, combine SDR and lead messages
    if request.lead_source == "email" and request.sdr_message and request.lead_message:
        request.query = (
            f"First initial conversation with client/lead\\n"
            f"{request.sdr_message}\\n"
            f"{request.lead_message}\\n\\n"
            f"This is our first message."
        )
```

---

## Complete Implementation Flow

### End-to-End Request Flow

```
1. Client sends POST /query/stream
   {
     "query": "What AI services do you offer?",
     "user_id": "user_123",
     "conversation_id": "conv_456",
     "model": "gpt-4",
     "kb_type": "custom"
   }

2. FastAPI receives request
   ↓
3. Load active prompt for user_id
   ↓
4. Create tools based on kb_type
   - retrieve_documents (custom or default KB)
   - DuckDuckGo search
   - LinkedIn tool
   ↓
5. Build LangGraph workflow
   - Agent node (decides actions)
   - Tools node (executes in parallel)
   - Checkpointer (PostgreSQL)
   ↓
6. Check for partial state from cancelled stream
   - If exists, restore to checkpointer
   ↓
7. Stream graph execution
   - Agent analyzes query
   - Decides to call retrieve_documents
   - Tool searches Supabase vector DB
   - Returns top documents after reranking
   - Agent synthesizes response
   ↓
8. Stream tokens to client
   - yield token chunks as SSE
   - Accumulate in memory
   - Periodically save partial state
   ↓
9. Stream completes
   - Clear partial state
   - Persist final message to checkpointer
   - Send sources
   - Send done event
   ↓
10. Client displays full response + sources
```

### Code Organization Summary

```
main.py                           # FastAPI app, route definitions
├── lifespan.py                   # Initialize checkpointer on startup
└── api/
    └── queries.py                # Main query handlers
        ├── handle_query()        # Non-streaming
        └── handle_query_stream() # Streaming with SSE

services/
├── llm_service.py                # Build LangGraph workflow
├── vectorstore_service.py        # Supabase operations
├── tools_service.py              # Create agent tools
├── reranked_service.py           # Cross-encoder reranking
├── partial_store.py              # In-memory partial state
└── data_loader_service.py        # Document loaders

core/
└── config.py                     # Supabase client, embeddings

models/
├── models.py                     # SQLModel schemas
└── schemas.py                    # Pydantic request/response models
```

---

## Best Practices from CustomizeGPT

### 1. **Parallel Tool Execution**

```python
# Don't execute tools sequentially - slow!
for tool_call in tool_calls:
    result = tool.run(args)

# DO execute in parallel - fast!
with ThreadPoolExecutor() as executor:
    futures = [executor.submit(tool.run, args) for ...]
```

### 2. **Rerank After Vector Search**

```python
# Vector search: fast but approximate
docs = vector_search(query, k=3)

# Rerank: slower but accurate
reranked = cross_encoder_rerank(query, docs)
best_docs = reranked[:2]
```

### 3. **Handle Stream Cancellation**

```python
try:
    async for chunk in stream:
        yield chunk
        accumulated += chunk

except asyncio.CancelledError:
    # Save partial before exiting
    await save_partial(conversation_id, accumulated)
    raise
```

### 4. **Use Connection Pooling**

```python
# Don't create new connections each request
async with AsyncConnectionPool(conninfo=DB_URI, max_size=20) as pool:
    checkpointer = AsyncPostgresSaver(pool)
```

### 5. **Clean Null Bytes**

```python
# PostgreSQL doesn't like \\u0000
def clean_value(v):
    return str(v).replace("\\u0000", "") if v else v
```

### 6. **Chunk Size Matters**

```python
# Too large: irrelevant info
# Too small: lost context
# CustomizeGPT uses:
RecursiveCharacterTextSplitter(
    chunk_size=200,     # Small for preciseness
    chunk_overlap=50    # Some context preservation
)
```

### 7. **Monitor Performance**

```python
import time

start = time.time()
result = some_operation()
end = time.time()
print(f"Operation took: {end - start:.4f}s")
```

---

## Running the Project

### Development

```bash
# Install dependencies
uv sync

# Set environment variables in .env

# Run development server
uvicorn main:app --reload --port 8000

# Access at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Production

```bash
# Run with multiple workers
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Or use gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Docker (Optional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Troubleshooting

### Issue: "Checkpointer table not found"

**Solution:**

```python
# Ensure lifespan runs setup
await checkpointer.setup()
```

### Issue: "Vector search returns nothing"

**Solution:**

```python
# Check if documents exist
result = supabase.table("documents").select("count").execute()
print(f"Documents in DB: {result.data}")

# Check user_id filter
filter_user_id = user_id or get_admin_user_id()
```

### Issue: "Stream cuts off early"

**Solution:**

```python
# Check nginx/proxy buffering
headers={
    "X-Accel-Buffering": "no",  # Disable buffering
    "Cache-Control": "no-cache"
}
```

### Issue: "Null byte in Postgres"

**Solution:**

```python
# Clean before inserting
content = content.replace("\\u0000", "")
```

---

## Next Steps

1. **Add More Tools**: Calculator, email sender, calendar
2. **Implement Caching**: Cache embeddings and responses
3. **Add Monitoring**: Log all requests, track performance
4. **Improve Prompts**: A/B test different system prompts
5. **Add Authentication**: Secure with JWT tokens
6. **Scale Vector DB**: Move to dedicated vector store (Pinecone, Weaviate)
7. **Add Analytics**: Track which tools are used most
8. **Implement Feedback**: Let users rate responses

---

## Resources

- **LangChain Docs**: https://python.langchain.com/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **Supabase Docs**: https://supabase.com/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **OpenAI API**: https://platform.openai.com/docs

---

## Summary

CustomizeGPT demonstrates a production-ready implementation of:

✅ **LangGraph** for stateful agent workflows  
✅ **Streaming** with partial state management  
✅ **RAG** with Supabase pgvector + reranking  
✅ **Parallel tool execution** for speed  
✅ **PostgreSQL checkpointing** for conversation persistence  
✅ **Multi-user support** with custom knowledge bases  
✅ **FastAPI** for modern async Python web framework

The project shows how to build a real-world AI assistant that:

- Remembers conversations
- Uses company-specific knowledge
- Streams responses smoothly
- Handles errors gracefully
- Scales to multiple users

**Start building and experimenting!** 🚀

```python
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import SQLChatMessageHistory
import asyncio
import uuid
from typing import Optional

app = FastAPI(title="AI Assistant API")

# Models
class Question(BaseModel):
    text: str
    session_id: Optional[str] = None
    stream: bool = False

class Response(BaseModel):
    answer: str
    session_id: str
    sources: list = []

# Global vectorstore
vectorstore = None

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    global vectorstore
    embeddings = OpenAIEmbeddings()
    vectorstore = Chroma(
        persist_directory="./vectordb",
        embedding_function=embeddings
    )
    print("Vector store loaded!")

def get_session_memory(session_id: str):
    """Get or create memory for session"""
    message_history = SQLChatMessageHistory(
        session_id=session_id,
        connection_string="sqlite:///sessions.db"
    )
    return ConversationBufferMemory(
        chat_memory=message_history,
        return_messages=True
    )

@app.post("/ask")
async def ask_question(question: Question):
    """Ask a question (non-streaming)"""

    # Generate session ID if not provided
    session_id = question.session_id or str(uuid.uuid4())

    # Get memory
    memory = get_session_memory(session_id)

    # Get relevant documents
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.get_relevant_documents(question.text)
    context = "\n\n".join([doc.page_content for doc in docs])

    # Create prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful AI assistant. Use the context to answer questions.\n\nContext: {context}"),
        ("user", "{question}")
    ])

    # Generate response
    llm = ChatOpenAI(model="gpt-4", temperature=0.7)
    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question.text
    })

    # Save to memory
    memory.chat_memory.add_user_message(question.text)
    memory.chat_memory.add_ai_message(response.content)

    # Return response
    return Response(
        answer=response.content,
        session_id=session_id,
        sources=[doc.metadata.get("source", "Unknown") for doc in docs]
    )

async def generate_stream(question: str, session_id: str):
    """Generate streaming response"""

    # Get memory
    memory = get_session_memory(session_id)

    # Get context
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.get_relevant_documents(question)
    context = "\n\n".join([doc.page_content for doc in docs])

    # Create prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful AI assistant. Use the context to answer questions.\n\nContext: {context}"),
        ("user", "{question}")
    ])

    # Stream response
    llm = ChatOpenAI(model="gpt-4", temperature=0.7, streaming=True)
    chain = prompt | llm

    full_response = ""
    async for chunk in chain.astream({"context": context, "question": question}):
        full_response += chunk.content
        yield f"data: {chunk.content}\n\n"
        await asyncio.sleep(0.01)

    # Save to memory
    memory.chat_memory.add_user_message(question)
    memory.chat_memory.add_ai_message(full_response)

    # Send sources
    sources = [doc.metadata.get("source", "Unknown") for doc in docs]
    yield f"data: [SOURCES]{sources}\n\n"

@app.post("/ask/stream")
async def ask_question_stream(question: Question):
    """Ask a question (streaming)"""
    session_id = question.session_id or str(uuid.uuid4())

    return StreamingResponse(
        generate_stream(question.text, session_id),
        media_type="text/event-stream"
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

# Run with: uvicorn main:app --reload
```

---

## Best Practices & Tips

### 1. **Always Handle Errors**

```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

def safe_llm_call(question: str) -> str:
    """Safe LLM call with error handling"""
    try:
        llm = ChatOpenAI(model="gpt-4", timeout=30)
        response = llm.invoke([HumanMessage(content=question)])
        return response.content
    except Exception as e:
        print(f"Error: {e}")
        return "I'm sorry, I encountered an error. Please try again."

# Usage
answer = safe_llm_call("What is AI?")
```

### 2. **Use Environment Variables for API Keys**

```python
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get API key
api_key = os.getenv("OPENAI_API_KEY")

# Use in LangChain
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(api_key=api_key)
```

### 3. **Chunk Documents Properly**

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Good chunking strategy
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,          # Not too small (loss of context)
    chunk_overlap=200,        # Not too large (redundancy)
    separators=["\n\n", "\n", ". ", " ", ""]  # Smart splitting
)
```

### 4. **Monitor Token Usage**

```python
from langchain_openai import ChatOpenAI
from langchain.callbacks import get_openai_callback

llm = ChatOpenAI(model="gpt-4")

with get_openai_callback() as cb:
    response = llm.invoke("Explain quantum computing")
    print(f"Tokens used: {cb.total_tokens}")
    print(f"Cost: ${cb.total_cost:.4f}")
```

### 5. **Cache Embeddings**

```python
from langchain_openai import OpenAIEmbeddings
from langchain.storage import LocalFileStore
from langchain.embeddings import CacheBackedEmbeddings

# Create cached embeddings
underlying_embeddings = OpenAIEmbeddings()
store = LocalFileStore("./embedding_cache")

cached_embeddings = CacheBackedEmbeddings.from_bytes_store(
    underlying_embeddings,
    store,
    namespace=underlying_embeddings.model
)

# Use cached embeddings (faster + cheaper)
```

### 6. **Use Async for Better Performance**

```python
from langchain_openai import ChatOpenAI
import asyncio

async def process_multiple_questions(questions: list):
    """Process multiple questions in parallel"""
    llm = ChatOpenAI(model="gpt-4")

    # Create tasks
    tasks = [llm.ainvoke(q) for q in questions]

    # Run in parallel
    responses = await asyncio.gather(*tasks)

    return [r.content for r in responses]

# Usage
questions = ["What is AI?", "What is ML?", "What is DL?"]
answers = asyncio.run(process_multiple_questions(questions))
```

### 7. **Validate Input**

```python
def validate_question(question: str) -> bool:
    """Validate user input"""
    if not question or len(question.strip()) == 0:
        return False
    if len(question) > 1000:  # Too long
        return False
    # Add more validation as needed
    return True
```

### 8. **Log Everything**

```python
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Use in your code
logger.info("User asked question: %s", question)
logger.error("Failed to get response: %s", error)
```

---

## Common Patterns Summary

### Pattern 1: Simple Q&A

```python
LLM → Answer
```

### Pattern 2: RAG (Document Q&A)

```python
Question → Retrieve Docs → LLM + Context → Answer
```

### Pattern 3: Agent with Tools

```python
Question → Plan → Execute Tools → Reflect → Answer
```

### Pattern 4: Chat with Memory

```python
Question + History → LLM → Answer + Save to Memory
```

### Pattern 5: Streaming Response

```python
Question → LLM Stream → Chunk by Chunk → Complete Response
```

---

## Troubleshooting Guide

### Issue: "Rate limit exceeded"

**Solution**: Add retry logic or use different API keys

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4",
    max_retries=3,
    request_timeout=60
)
```

### Issue: "Context too long"

**Solution**: Reduce chunk size or use summary

```python
from langchain.chains.summarize import load_summarize_chain

# Summarize long documents first
chain = load_summarize_chain(llm, chain_type="map_reduce")
summary = chain.run(long_documents)
```

### Issue: "Slow responses"

**Solution**: Use caching and async

```python
from langchain.cache import InMemoryCache
from langchain.globals import set_llm_cache

set_llm_cache(InMemoryCache())
```

---

## Next Steps

1. **Start Simple**: Begin with basic LLM calls
2. **Add Memory**: Make your app remember conversations
3. **Add Documents**: Implement RAG for your data
4. **Add Streaming**: Make responses feel faster
5. **Add Persistence**: Save everything to databases
6. **Build Agents**: Create complex workflows with LangGraph
7. **Go Production**: Add error handling, logging, monitoring

---

## Resources

- **LangChain Docs**: https://python.langchain.com/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **OpenAI API**: https://platform.openai.com/docs
- **Vector Databases**: Chroma, Pinecone, Weaviate
- **Deployment**: FastAPI, Streamlit, Gradio

---

## Final Tips

1. **Read error messages** - They usually tell you exactly what's wrong
2. **Start with small examples** - Test each component separately
3. **Use print statements** - See what's happening at each step
4. **Check your API keys** - Most errors are authentication issues
5. **Join communities** - LangChain Discord, Reddit, Stack Overflow
6. **Build projects** - The best way to learn is by doing!

---

**Remember**: Every expert was once a beginner. Start small, build incrementally, and don't be afraid to experiment. Happy coding! 🚀
