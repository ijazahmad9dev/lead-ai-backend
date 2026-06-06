# System Architecture Diagrams

## LeadAI Platform - Visual Documentation

This document provides visual representations of the system architecture, data flows, and key technical components.

---

## 1. Complete System Architecture

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                        END USERS (Browser/Mobile)                        ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                                 │ HTTPS
                                 │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━▼━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                    FRONTEND - Next.js 16 (Vercel)                        ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃  Public Pages        │  Protected Pages (NextAuth Middleware)    ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━┿━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  • Authentication    │  • User Dashboard                         ┃   ┃
┃   ┃  • Sign In/Sign Up   │  • AI Chat Interface                      ┃   ┃
┃   ┃  • Home Page         │  • File Management                        ┃   ┃
┃   ┃                      │  • Prompt Management                      ┃   ┃
┃   ┃                      │  • Admin Panel (Role Check)               ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━┷━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃              Next.js API Layer                                    ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  • Authentication     → NextAuth handlers                        ┃   ┃
┃   ┃  • Admin Functions    → User CRUD, role management               ┃   ┃
┃   ┃  • Chat Management    → Conversation operations (proxy to Python)┃   ┃
┃   ┃  • Prompt Operations  → Prompt CRUD operations                   ┃   ┃
┃   ┃  • Lead Management    → Lead capture and management              ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   Technology: TypeScript, React 19, TailwindCSS, React Query, Drizzle   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                                 │
                                 │ HTTP/SSE (Server-Sent Events)
                                 │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━▼━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃              BACKEND - FastAPI Python (Cloud Run/Railway)                ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃                        REST API Layer                              ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  • Query Processing       → JSON response (legacy)                ┃   ┃
┃   ┃  • Query Streaming        → SSE streaming response                ┃   ┃
┃   ┃  • Conversation Retrieval → Get conversation history              ┃   ┃
┃   ┃  • Conversation Deletion  → Delete conversation                   ┃   ┃
┃   ┃  • Document Upload        → Multi-file upload + vectorize         ┃   ┃
┃   ┃  • Document Listing       → List user's documents                 ┃   ┃
┃   ┃  • Document Deletion      → Remove document + embeddings          ┃   ┃
┃   ┃  • Prompt Generation      → AI-generated system prompts           ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃                      Service Layer                                ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  llm_service         → LangGraph workflow orchestration          ┃   ┃
┃   ┃  vectorstore_service → RAG pipeline, embeddings, retrieval       ┃   ┃
┃   ┃  tools_service       → Tool definitions (retriever, search, etc) ┃   ┃
┃   ┃  reranked_service    → Cross-encoder reranking                   ┃   ┃
┃   ┃  data_loader_service → Document parsing (PDF, DOCX, TXT)         ┃   ┃
┃   ┃  linkedin_service    → LinkedIn API integration                  ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   Technology: Python 3.13, FastAPI, LangChain, LangGraph, asyncio       ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                                 │
                                 │ PostgreSQL Protocol (Connection Pool: 20)
                                 │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━▼━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃            DATA LAYER - Supabase PostgreSQL 15 + pgvector                ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃  Relational Tables (Drizzle ORM + Direct SQL)                     ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  users              → Authentication, roles, metadata            ┃   ┃
┃   ┃  conversations      → Chat threads (title, user_id, timestamps)  ┃   ┃
┃   ┃  messages           → Individual messages (role, content)        ┃   ┃
┃   ┃  prompts            → System prompts (active/inactive flag)      ┃   ┃
┃   ┃  user_files         → Uploaded file metadata                     ┃   ┃
┃   ┃  model_usage        → Token tracking, cost analytics             ┃   ┃
┃   ┃  user_memories      → Long-term user preference storage          ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃  Vector Store (pgvector extension)                               ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  documents          → content, embedding vector(1536), metadata  ┃   ┃
┃   ┃  Index: ivfflat     → Fast approximate nearest neighbor search   ┃   ┃
┃   ┃  Function: match_documents(query_vec, k, user_id_filter)         ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃  LangGraph State Management (auto-created by checkpointer)       ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃  checkpoints        → State snapshots (JSON), thread_id          ┃   ┃
┃   ┃  checkpoint_blobs   → Large binary state data (BYTEA)            ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┃   Extensions: uuid-ossp, pgcrypto, vector                                ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                                 │
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━▼━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                        EXTERNAL SERVICES                                 ┃
┃   ┏━━━━━━━━━━━━━━━━┓  ┏━━━━━━━━━━━━━━━━┓  ┏━━━━━━━━━━━━━━━━━━━━━━┓   ┃
┃   ┃  OpenAI API     ┃  ┃ DuckDuckGo API  ┃  ┃  LinkedIn/RapidAPI  ┃   ┃
┃   ┣━━━━━━━━━━━━━━━━┫  ┣━━━━━━━━━━━━━━━━┫  ┣━━━━━━━━━━━━━━━━━━━━━━┫   ┃
┃   ┃ • GPT-4o        ┃  ┃ • Web search    ┃  ┃ • Profile scraping  ┃   ┃
┃   ┃ • GPT-4o-mini   ┃  ┃ • No API key    ┃  ┃ • Company info      ┃   ┃
┃   ┃ • Embeddings    ┃  ┃ • 10 req/s      ┃  ┃ • Rate limited      ┃   ┃
┃   ┃ • Streaming     ┃  ┃                 ┃  ┃                     ┃   ┃
┃   ┗━━━━━━━━━━━━━━━━┛  ┗━━━━━━━━━━━━━━━━┛  ┗━━━━━━━━━━━━━━━━━━━━━━┛   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

## 2. RAG Pipeline Data Flow

```
┌───────────────────────────────────────────────────────────────────────┐
│                    DOCUMENT INGESTION PIPELINE                        │
└───────────────────────────────────────────────────────────────────────┘

    User Uploads Document
           │
           ▼
    ┏━━━━━━━━━━━━━━━┓
    ┃ File Validation┃  (Size, Type: PDF/DOCX/TXT)
    ┗━━━━━━━┯━━━━━━━┛
            │
            ▼
    ┏━━━━━━━━━━━━━━━┓
    ┃ Parse Document ┃  PyPDFLoader / Docx2txtLoader
    ┗━━━━━━━┯━━━━━━━┛
            │
            ▼
    ┏━━━━━━━━━━━━━━━┓
    ┃ Clean Text     ┃  Remove null bytes, validate UTF-8
    ┗━━━━━━━┯━━━━━━━┛
            │
            ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Chunk Text                        ┃
    ┃ RecursiveCharacterTextSplitter    ┃
    ┃ • chunk_size: 200 tokens          ┃
    ┃ • chunk_overlap: 50 tokens        ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Generate Embeddings               ┃
    ┃ OpenAI text-embedding-ada-002     ┃
    ┃ Dimension: 1536                   ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Store in PostgreSQL (pgvector)   ┃
    ┃ Table: documents                  ┃
    ┃ • id (uuid)                       ┃
    ┃ • content (text)                  ┃
    ┃ • embedding (vector(1536))        ┃
    ┃ • metadata (jsonb)                ┃
    ┃ • user_id (text) ← Multi-tenancy  ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┌───────────────────────────────────────────────────────────────────────┐
│                    QUERY PROCESSING PIPELINE                          │
└───────────────────────────────────────────────────────────────────────┘

    User Sends Query
           │
           ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Generate Query Embedding          ┃
    ┃ OpenAI text-embedding-ada-002     ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Vector Similarity Search (PostgreSQL)      ┃
    ┃ match_documents(query_embedding, k=3)      ┃
    ┃ Filter: user_id (for custom KB)           ┃
    ┃ Returns: Top 3 by cosine similarity         ┃
    ┃ Time: ~10-40ms                              ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Rerank with Cross-Encoder                  ┃
    ┃ cross-encoder/ms-marco-MiniLM-L-6-v2       ┃
    ┃ Scores: [query, doc] pairs                 ┃
    ┃ Returns: Top 2 by rerank_score              ┃
    ┃ Time: ~50-80ms                              ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Format Context for LLM                     ┃
    ┃ "Rerank Score: 0.876                       ┃
    ┃  Source: company_profile.pdf, page 3       ┃
    ┃  Content: [relevant text]..."              ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ LangGraph Agent Invocation                 ┃
    ┃ Tools: [retrieve_documents, web, linkedin] ┃
    ┃ Context injected into system message       ┃
    ┗━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                  │
                  ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ GPT-4o Streaming Response                  ┃
    ┃ Tokens streamed to user via SSE            ┃
    ┃ State saved to PostgreSQL checkpointer     ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

## 3. LangGraph Agent Workflow

```
┌──────────────────────────────────────────────────────────────────────┐
│                 LangGraph State Machine Execution                    │
└──────────────────────────────────────────────────────────────────────┘

                              START
                                │
                                │ Input: {messages: [HumanMessage]}
                                │ Config: {thread_id: conversation_id}
                                ▼
                    ┏━━━━━━━━━━━━━━━━━━━━━┓
                    ┃    AGENT NODE       ┃
                    ┃                     ┃
                    ┃ 1. Load checkpoint  ┃ ◄─┐
                    ┃ 2. Build messages:  ┃   │
                    ┃    [SystemMessage,  ┃   │
                    ┃     ...history,     ┃   │
                    ┃     HumanMessage]   ┃   │
                    ┃ 3. Invoke LLM       ┃   │
                    ┃ 4. Check tool_calls ┃   │
                    ┗━━━━━━━━━┯━━━━━━━━━━━┛   │
                              │               │
                              │               │
                    ┌─────────┴─────────┐     │
                    │                   │     │
         ┌──────────▼────────┐  ┌───────▼────────────┐
         │  tool_calls=[]    │  │  tool_calls=[...]  │
         │  (No tools)       │  │                    │
         └──────────┬────────┘  └───────┬────────────┘
                    │                   │
                    │                   ▼
                    │       ┏━━━━━━━━━━━━━━━━━━━━━━━┓
                    │       ┃    TOOLS NODE         ┃
                    │       ┃  (Parallel Execution) ┃
                    │       ┃                       ┃
                    │       ┃ ThreadPoolExecutor    ┃
                    │       ┃ Runs all tools async  ┃
                    │       ┃                       ┃
                    │       ┃ Tool 1: retrieve_docs ┃
                    │       ┃ Tool 2: web_search    ┃
                    │       ┃ Tool 3: linkedin_api  ┃
                    │       ┃                       ┃
                    │       ┃ Returns: ToolMessages ┃
                    │       ┗━━━━━━━━━┯━━━━━━━━━━━━━┛
                    │                 │
                    │                 │
                    │                 ▼
                    │       ┏━━━━━━━━━━━━━━━━━━━━━━━┓
                    │       ┃ CHECKPOINT SAVE       ┃
                    │       ┃ PostgreSQL            ┃
                    │       ┃ • thread_id           ┃
                    │       ┃ • messages array      ┃
                    │       ┃ • metadata            ┃
                    │       ┗━━━━━━━━━┯━━━━━━━━━━━━━┛
                    │                 │
                    │                 └─────────────┘
                    │                       Loop back
                    │
                    ▼
                   END
                    │
                    │ Output: {messages: [..., AIMessage]}
                    ▼
            Return to Application

┌──────────────────────────────────────────────────────────────────────┐
│                   State Persistence Example                          │
└──────────────────────────────────────────────────────────────────────┘

checkpoints table:
┌──────────────────────┬──────────────────────────────────────┐
│ thread_id            │ checkpoint (JSONB)                   │
├──────────────────────┼──────────────────────────────────────┤
│ conv-123-abc         │ {                                    │
│                      │   "ts": "2026-03-11T10:30:00",       │
│                      │   "channel_values": {                │
│                      │     "messages": [                    │
│                      │       {"role": "user",               │
│                      │        "content": "Tell me about X"},│
│                      │       {"role": "assistant",          │
│                      │        "content": "X is...",         │
│                      │        "tool_calls": []},            │
│                      │       {"role": "user",               │
│                      │        "content": "And Y?"}          │
│                      │     ]                                │
│                      │   }                                  │
│                      │ }                                    │
└──────────────────────┴──────────────────────────────────────┘
```

---

## 4. Streaming Response Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│           Real-Time Streaming with State Persistence                 │
└──────────────────────────────────────────────────────────────────────┘

    User sends message
           │
           ▼
    Stream Query Request
           │
           ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Initialize LangGraph Workflow                          ┃
    ┃ • Load or restore partial response from cache          ┃
    ┃ • Set config: thread_id = conversation_id              ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                             │
                             ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ graph.astream_events(...)                              ┃
    ┃ Async generator that yields events:                    ┃
    ┃ • on_chat_model_start                                  ┃
    ┃ • on_chat_model_stream ← Token by token               ┃
    ┃ • on_chat_model_end                                    ┃
    ┃ • on_tool_start, on_tool_end                           ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                             │
                             │ For each token event:
                             ▼
    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
    ┃ Process Token Event                                    ┃
    ┃ 1. Accumulate token: full_response += token           ┃
    ┃ 2. Yield SSE: data: {"type":"content","content":"tok"}┃
    ┃ 3. Check thresholds:                                   ┃
    ┃    - Every 512 characters OR                           ┃
    ┃    - Every 3 seconds                                   ┃
    ┃    → Save partial response to Redis/in-memory cache    ┃
    ┗━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                             │
                             │
                   ┌─────────┴─────────┐
                   │                   │
        ┌──────────▼────────┐   ┌──────▼──────────────┐
        │ Stream Completes  │   │ Stream Cancelled    │
        │ (Success)         │   │ (User aborts)       │
        └──────────┬────────┘   └──────┬──────────────┘
                   │                   │
                   │                   │
                   ▼                   ▼
    ┏━━━━━━━━━━━━━━━━━━━━┓   ┏━━━━━━━━━━━━━━━━━━━━┓
    ┃ Final Checkpoint   ┃   ┃ Partial Cached     ┃
    ┃ graph.aupdate_state┃   ┃ Restored on next   ┃
    ┃ Save full message  ┃   ┃ message            ┃
    ┃ to PostgreSQL      ┃   ┃                    ┃
    ┗━━━━━━━━┯━━━━━━━━━━━┛   ┗━━━━━━━━━━━━━━━━━━━━┛
             │
             ▼
    ┏━━━━━━━━━━━━━━━━━━━━┓
    ┃ Return Metadata    ┃
    ┃ • message_id       ┃
    ┃ • sources          ┃
    ┃ • token_usage      ┃
    ┗━━━━━━━━━━━━━━━━━━━━┛

┌──────────────────────────────────────────────────────────────────────┐
│                      SSE Message Format                              │
└──────────────────────────────────────────────────────────────────────┘

data: {"type":"content","content":"Hello"}
data: {"type":"content","content":" world"}
data: {"type":"content","content":"!"}
data: {"type":"sources","sources":[...]}
data: {"type":"done","message_id":"uuid-123"}

Client (JavaScript):
const eventSource = new EventSource(streamEndpoint);
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'content') {
    appendToChat(data.content);
  }
};
```

---

## 5. Multi-Tenancy Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│              User Isolation & Knowledge Base Separation              │
└──────────────────────────────────────────────────────────────────────┘

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ PostgreSQL Database (Shared Instance)                              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

documents table
┌────────┬─────────────┬──────────────┬──────────────┬────────────────┐
│   id   │  user_id    │   content    │  embedding   │   metadata     │
├────────┼─────────────┼──────────────┼──────────────┼────────────────┤
│ uuid-1 │ admin-uuid  │ "Company..." │ [0.1, 0.2...]│ {source: ...}  │  ◄─┐
│ uuid-2 │ admin-uuid  │ "Services..."│ [0.3, 0.1...]│ {source: ...}  │  ◄─┤
│ uuid-3 │ user-A-uuid │ "My notes..."│ [0.5, 0.8...]│ {source: ...}  │  ◄─┼─┐
│ uuid-4 │ user-A-uuid │ "Project..." │ [0.2, 0.9...]│ {source: ...}  │  ◄─┼─┤
│ uuid-5 │ user-B-uuid │ "Confidential│ [0.7, 0.3...]│ {source: ...}  │  ◄─┼─┼─┐
│ uuid-6 │ user-B-uuid │ "Client X..."│ [0.4, 0.6...]│ {source: ...}  │  ◄─┼─┼─┤
└────────┴─────────────┴──────────────┴──────────────┴────────────────┘    │ │ │
                                                                            │ │ │
        Default KB                    User A KB          User B KB          │ │ │
        (Shared)                      (Private)          (Private)          │ │ │
                                                                            │ │ │
┌───────────────────────────────────────────────────────────────────────┐  │ │ │
│                Query with User ID Filtering                           │  │ │ │
└───────────────────────────────────────────────────────────────────────┘  │ │ │
                                                                            │ │ │
User A queries with kb_type="default":                                     │ │ │
  match_documents(query_vec, k=3, filter_user_id="admin-uuid")  ──────────┘ │ │
  Returns: [uuid-1, uuid-2] ← Default KB only                               │ │
                                                                             │ │
User A queries with kb_type="custom":                                       │ │
  match_documents(query_vec, k=3, filter_user_id="user-A-uuid")  ───────────┘ │
  Returns: [uuid-3, uuid-4] ← User A's KB only                                │
                                                                              │
User B queries with kb_type="custom":                                        │
  match_documents(query_vec, k=3, filter_user_id="user-B-uuid")  ────────────┘
  Returns: [uuid-5, uuid-6] ← User B's KB only

┌───────────────────────────────────────────────────────────────────────┐
│                    Access Control Matrix                              │
└───────────────────────────────────────────────────────────────────────┘

╔════════════╦═══════════════╦═══════════════╦════════════════════╗
║ User Type  ║ Default KB    ║ Own Custom KB ║ Others' Custom KB  ║
╠════════════╬═══════════════╬═══════════════╬════════════════════╣
║ Admin      ║ ✅ Read/Write ║ ✅ Read/Write ║ ✅ Read/Write      ║
║ Regular    ║ ✅ Read Only  ║ ✅ Read/Write ║ ❌ No Access       ║
╚════════════╩═══════════════╩═══════════════╩════════════════════╝

Implementation:
- Frontend: User selects kb_type in UI dropdown
- Backend: Passes filter_user_id to match_documents function
- Database: WHERE clause filters by user_id
- Security: No cross-user data leakage possible
```

---

## 6. Deployment & Infrastructure

```
┌──────────────────────────────────────────────────────────────────────┐
│                    Production Deployment Topology                    │
└──────────────────────────────────────────────────────────────────────┘

                           ┌─────────────────┐
                           │   Users/Clients │
                           └────────┬────────┘
                                    │ HTTPS
                                    │
           ┌────────────────────────┴────────────────────────┐
           │                                                  │
           ▼                                                  ▼
┏━━━━━━━━━━━━━━━━━━━━━┓                         ┏━━━━━━━━━━━━━━━━━━━━━┓
┃ Vercel Edge Network ┃                         ┃  Cloud DNS          ┃
┃ (CDN + Hosting)     ┃                         ┃  • Route 53 / CF    ┃
┣━━━━━━━━━━━━━━━━━━━━━┫                         ┗━━━━━━━━━━━━━━━━━━━━━┛
┃ • Next.js SSR       ┃
┃ • API Routes        ┃
┃ • Static Assets     ┃
┃ • Auto-scaling      ┃
┃ • Global CDN        ┃
┗━━━━━━━━━┯━━━━━━━━━━━┛
          │
          │ HTTP API Calls
          │ (NEXT_PUBLIC_API_BASE)
          ▼
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Load Balancer (Optional for multi-instance)        ┃
┃ • NGINX / Cloud Load Balancer                      ┃
┃ • Health checks: /health                           ┃
┃ • SSL termination                                  ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━┯━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                         │
           ┌─────────────┴─────────────┐
           │                           │
           ▼                           ▼
┏━━━━━━━━━━━━━━━━━━━┓     ┏━━━━━━━━━━━━━━━━━━━┓
┃ FastAPI Instance 1┃     ┃ FastAPI Instance 2┃
┣━━━━━━━━━━━━━━━━━━━┫     ┣━━━━━━━━━━━━━━━━━━━┫
┃ Container (Docker)┃     ┃ Container (Docker)┃
┃ • Python 3.13     ┃     ┃ • Python 3.13     ┃
┃ • FastAPI         ┃     ┃ • FastAPI         ┃
┃ • LangGraph       ┃     ┃ • LangGraph       ┃
┃ • CPU: 2 cores    ┃     ┃ • CPU: 2 cores    ┃
┃ • RAM: 2GB        ┃     ┃ • RAM: 2GB        ┃
┗━━━━━━━━━┯━━━━━━━━━┛     ┗━━━━━━━━━┯━━━━━━━━━┛
          │                         │
          └─────────────┬───────────┘
                        │
                        │ Connection Pool (20 connections/instance)
                        │
                        ▼
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Supabase PostgreSQL (Managed Service)              ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • PostgreSQL 15                                    ┃
┃ • pgvector extension                               ┃
┃ • Connection Pooler: 100-500 connections           ┃
┃ • Automatic backups (daily, 30-day retention)      ┃
┃ • Read replicas (optional for analytics)           ┃
┃ • High availability (multi-AZ)                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┌─────────────────────────────────────────────────────────────┐
│             External Service Dependencies                   │
└─────────────────────────────────────────────────────────────┘

┏━━━━━━━━━━━━━━━┓  ┏━━━━━━━━━━━━━━━┓  ┏━━━━━━━━━━━━━━━┓
┃  OpenAI API   ┃  ┃  DuckDuckGo   ┃  ┃  RapidAPI     ┃
┣━━━━━━━━━━━━━━━┫  ┣━━━━━━━━━━━━━━━┫  ┣━━━━━━━━━━━━━━━┫
┃ • LLM calls   ┃  ┃ • Web search  ┃  ┃ • LinkedIn    ┃
┃ • Embeddings  ┃  ┃ • No auth     ┃  ┃ • Rate limits ┃
┃ • 99.9% SLA   ┃  ┃               ┃  ┃               ┃
┗━━━━━━━━━━━━━━━┛  ┗━━━━━━━━━━━━━━━┛  ┗━━━━━━━━━━━━━━━┛

┌─────────────────────────────────────────────────────────────┐
│              Infrastructure as Code (Optional)              │
└─────────────────────────────────────────────────────────────┘

# docker-compose.yml (for local development or self-hosted)
version: '3.8'
services:
  frontend:
    build: ./my-ai-app
    ports: ["3000:3000"]
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - NEXT_PUBLIC_API_BASE=http://backend:8000

  backend:
    build: ./CustomizeGPT
    ports: ["8000:8000"]
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - OPENAI_API_KEY=${OPENAI_API_KEY}

  postgres:
    image: ankane/pgvector:latest
    ports: ["5432:5432"]
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## 7. Security Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                      Security Layers & Controls                      │
└──────────────────────────────────────────────────────────────────────┘

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 1: Network Security                                          ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • HTTPS everywhere (TLS 1.3)                                       ┃
┃ • CORS configured: allow_origins=["*"] (configure for prod)        ┃
┃ • Rate limiting (Future: Redis-based)                              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 2: Authentication (NextAuth.js)                              ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • Credentials provider with bcrypt password hashing                ┃
┃ • JWT-based sessions (no server-side session storage)              ┃
┃ • Secure cookie: httpOnly, sameSite, secure flags                  ┃
┃ • Session expiry: 30 days (configurable)                           ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 3: Authorization (Role-Based Access Control)                 ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • User roles: "admin" | "user"                                      ┃
┃ • Middleware protection: /dashboard/* routes                        ┃
┃ • Admin-only routes: /admin/*                                       ┃
┃ • API-level checks: validate session + role in each handler         ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 4: Data Isolation (Multi-Tenancy)                            ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • User ID filtering in all database queries                        ┃
┃ • No cross-user data access possible                               ┃
┃ • Supabase RLS (Row Level Security) - Optional enhancement         ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 5: Input Validation                                          ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • Pydantic models validate all API inputs                          ┃
┃ • File type validation: PDF, DOCX, TXT only                        ┃
┃ • File size limits enforced                                        ┃
┃ • XSS protection: React escapes by default                         ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 6: Secrets Management                                        ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • Environment variables for all secrets                            ┃
┃ • No hardcoded credentials in codebase                             ┃
┃ • .env files excluded from Git (.gitignore)                        ┃
┃ • Production: Vercel/Cloud provider secret managers                ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Layer 7: Audit Logging (Future Enhancement)                        ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ • Log all API requests (user_id, endpoint, timestamp)              ┃
┃ • Track file uploads/deletions                                     ┃
┃ • Monitor failed authentication attempts                           ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

---

## 8. Cost & Performance Optimization

```
┌──────────────────────────────────────────────────────────────────────┐
│                   Performance Optimization Strategies                │
└──────────────────────────────────────────────────────────────────────┘

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Database Optimizations                                              ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ ✅ pgvector ivfflat index on embedding column                       ┃
┃ ✅ Connection pooling (20 connections per instance)                 ┃
┃ ✅ Async PostgreSQL driver (psycopg 3 async)                        ┃
┃ 🔜 Query result caching (Redis, 5-min TTL)                          ┃
┃ 🔜 Read replicas for analytics queries                              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ AI/ML Optimizations                                                 ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ ✅ Parallel tool execution (ThreadPoolExecutor)                     ┃
┃ ✅ Batch embedding generation (10 chunks at a time)                 ┃
┃ ✅ Streaming responses (lower perceived latency)                    ┃
┃ ✅ Cross-encoder runs locally (no API call)                         ┃
┃ 🔜 Embedding caching (identical queries)                            ┃
┃ 🔜 Fine-tuned embeddings (company-specific)                         ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Cost Management                                                     ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ ✅ pgvector (no separate vector DB → save $70-200/month)            ┃
┃ ✅ DuckDuckGo search (free vs Google $5/1000 queries)               ┃
┃ ✅ Cloud Run auto-scaling (pay per use)                             ┃
┃ ✅ GPT-4o-mini option (10x cheaper than GPT-4o)                     ┃
┃ 🔜 Token usage tracking & user quotas                               ┃
┃ 🔜 Prompt compression (remove redundant context)                    ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Current Monthly Cost Estimate (1000 queries/month):
┌─���────────────────────────┬────────────┐
│ Service                  │ Cost (USD) │
├──────────────────────────┼────────────┤
│ Supabase Pro             │ $25        │
│ Vercel Pro               │ $20        │
│ Cloud Run (FastAPI)      │ $10-20     │
│ OpenAI API (GPT-4o-mini) │ $30-50     │
├──────────────────────────┼────────────┤
│ TOTAL                    │ $85-115    │
└──────────────────────────┴────────────┘

Scaling to 10,000 queries/month:
┌──────────────────────────┬────────────┐
│ Supabase Pro             │ $25        │
│ Vercel Pro               │ $20        │
│ Cloud Run (FastAPI)      │ $30-50     │
│ OpenAI API               │ $300-500   │
├──────────────────────────┼────────────┤
│ TOTAL                    │ $375-595   │
└──────────────────────────┴────────────┘
```

---

## Document Metadata

**Version**: 1.0  
**Last Updated**: March 11, 2026  
**Companion Documents**:

- [TECHNICAL_WALKTHROUGH.md](TECHNICAL_WALKTHROUGH.md) - Detailed technical deep-dive
- [SystemArchitecture.md](SystemArchitecture.md) - Original architecture document
- [README.md](README.md) - Setup and API documentation

**Usage**: Share this document with clients, investors, or technical stakeholders to demonstrate system design expertise and production-ready architecture.
