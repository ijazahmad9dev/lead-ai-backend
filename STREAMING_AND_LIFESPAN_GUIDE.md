# 🔄 CustomizeGPT: Lifespan & Streaming Implementation Guide

## Table of Contents

- [Lifespan Management](#lifespan-management)
- [Streaming Implementation](#streaming-implementation)
- [Cancellation Handling](#cancellation-handling)
- [Complete Flow Examples](#complete-flow-examples)

---

## 📦 Lifespan Management

### What is Lifespan? (`app/lifespan.py`)

The lifespan context manager initializes resources when the FastAPI app starts and cleans them up when it shuts down.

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
    global pool, checkpointer

    # STARTUP: Create async connection pool
    async with AsyncConnectionPool(conninfo=SUPABASE_DB_URI, max_size=20) as p:
        pool = p

        # Initialize the ASYNC checkpointer
        checkpointer = AsyncPostgresSaver(pool)

        # Run setup to create necessary tables if they don't exist
        await checkpointer.setup()

        yield  # ← Application runs here

    # SHUTDOWN: Pool closes automatically when context exits
```

### How It Works

```
1. FastAPI starts
   ↓
2. lifespan() context manager enters
   ↓
3. AsyncConnectionPool created (20 connections to PostgreSQL)
   ↓
4. AsyncPostgresSaver initialized with the pool
   ↓
5. checkpointer.setup() creates LangGraph state tables
   ↓
6. yield → App starts handling requests
   ↓
7. (App runs normally)
   ↓
8. FastAPI shuts down
   ↓
9. Context exits → Pool closes automatically
```

### Benefits

#### 1. **Connection Pooling**

```python
max_size=20  # Maintains 20 reusable database connections
```

- ✅ **Fast**: Reuses existing connections instead of creating new ones
- ✅ **Efficient**: Handles concurrent requests without opening new connections
- ✅ **Stable**: Prevents "too many connections" database errors

**Without pooling:**

```
Request 1 → Open connection → Query → Close connection
Request 2 → Open connection → Query → Close connection  ❌ SLOW
Request 3 → Open connection → Query → Close connection
```

**With pooling:**

```
Request 1 → Get connection from pool → Query → Return to pool
Request 2 → Get connection from pool → Query → Return to pool  ✅ FAST
Request 3 → Get connection from pool → Query → Return to pool
```

#### 2. **State Persistence**

```python
checkpointer = AsyncPostgresSaver(pool)
```

- LangGraph saves conversation state to PostgreSQL
- Conversations survive server restarts
- Users can continue conversations across sessions

**Example:**

```
User: "What services do you offer?"
AI: "We offer web development, AI consulting..."
[Server restarts]
User: "Tell me more about AI consulting"
AI: "As I mentioned, our AI consulting includes..." ✅ (Remembers context)
```

#### 3. **Automatic Table Creation**

```python
await checkpointer.setup()
```

Creates these tables automatically:

- `checkpoints` - Stores conversation state
- `checkpoint_writes` - Stores state update operations

#### 4. **Graceful Cleanup**

```python
async with AsyncConnectionPool(...) as p:
    # ...
    yield
# Pool closes automatically here
```

- No connection leaks
- Proper shutdown sequence
- Resources freed properly

### Integration with FastAPI

```python
from fastapi import FastAPI
from app.lifespan import lifespan

app = FastAPI(
    title="CustomizeGPT API",
    lifespan=lifespan  # ← Hooks into FastAPI lifecycle
)

# Now all routes can use the global `checkpointer`
from app.lifespan import checkpointer
```

---

## 📡 Streaming Implementation

### Overview (`app/api/queries.py`)

The streaming implementation sends AI responses token-by-token to the client in real-time using Server-Sent Events (SSE).

### Complete Flow

```python
async def handle_query_stream(request: QueryRequest):
    PARTIAL_CHAR_THRESHOLD = 512  # Save partial every 512 chars
    PARTIAL_TIME_THRESHOLD = 3.0  # Or every 3 seconds

    async def event_generator():
        accumulated_response = ""
        final_msg_id = "lc_run--" + str(uuid.uuid4())
        sources = []

        try:
            # 1. SETUP PHASE
            # Get system prompt based on lead source
            active_prompt_data = get_active_prompt(request.user_id)
            if request.lead_source == "email":
                system_prompt = EMAIL_SYSTEM_PROMPT
            elif request.lead_source == "linkedin":
                system_prompt = LINKEDIN_SYSTEM_PROMPT
            else:
                system_prompt = DEFAULT_SYSTEM_PROMPT

            # Create tools
            use_user_kb = request.kb_type == "custom"
            tools = create_retriever_tool(user_id=request.user_id, force_user_kb=use_user_kb)
            tools.append(search_google_tool())
            tools.append(linkedin_tool())

            # Build LangGraph workflow
            graph = build_workflow(tools, system_prompt, checkpointer, request.model)
            config = {"configurable": {"thread_id": request.conversation_id}}

            # 2. RESTORE PHASE
            # Check if previous stream was cancelled
            await _restore_partial_if_exists(graph, config, request.conversation_id)

            # 3. STREAMING PHASE
            chars_since_partial = 0
            last_partial_time = time.time()
            partial_save_task = None

            async for event in graph.astream_events(
                {"messages": [HumanMessage(content=request.query)]},
                config=config,
                version="v2"
            ):
                kind = event.get("event")

                # Handle streaming tokens
                if kind == "on_chat_model_stream":
                    chunk = event.get("data", {}).get("chunk", {})
                    if hasattr(chunk, "content") and chunk.content:
                        token = chunk.content
                        accumulated_response += token
                        chars_since_partial += len(token)

                        # Send token to client immediately
                        yield f"data: {json.dumps({'type': 'content', 'data': token})}\n\n"

                        # Periodically save partial state
                        now = time.time()
                        should_flush = (
                            chars_since_partial >= PARTIAL_CHAR_THRESHOLD
                            or (now - last_partial_time) >= PARTIAL_TIME_THRESHOLD
                        )
                        if should_flush:
                            chars_since_partial = 0
                            last_partial_time = now
                            if partial_save_task is None or partial_save_task.done():
                                snapshot = accumulated_response
                                partial_save_task = asyncio.create_task(
                                    save_partial(request.conversation_id, snapshot)
                                )

                # Handle model completion (get token counts)
                elif kind == "on_chat_model_end":
                    output = event.get("data", {}).get("output", {})
                    if hasattr(output, "id") and output.id:
                        final_msg_id = output.id
                    if hasattr(output, "usage_metadata"):
                        total_input_tokens = output.usage_metadata.get("input_tokens", 0)
                        total_output_tokens = output.usage_metadata.get("output_tokens", 0)

                # Handle tool results (sources)
                elif kind == "on_tool_end" and use_user_kb:
                    output = event.get("data", {}).get("output", {})
                    if hasattr(output, "artifact") and output.artifact:
                        for item in output.artifact:
                            sources.append({
                                "source": item["metadata"].get("source", "Unknown"),
                                "content": item.get("page_content", ""),
                                "rerank_score": item.get("rerank_score", 0)
                            })

            # 4. FINALIZATION PHASE
            # Wait for in-flight partial save
            if partial_save_task and not partial_save_task.done():
                await partial_save_task

            # Persist final complete message to checkpointer
            if accumulated_response and graph and config:
                await _persist_final(graph, config, accumulated_response, final_msg_id)

            # Clean up partial store
            await delete_partial(request.conversation_id)

            # Deduplicate and sort sources
            if sources:
                unique = {s["source"]: s for s in sources}
                sources = sorted(unique.values(), key=lambda x: x.get("rerank_score", 0), reverse=True)

            # Log usage for analytics/billing
            log_model_usage(
                request.user_id,
                request.model,
                total_input_tokens,
                total_output_tokens,
                request.query,
                accumulated_response
            )

            # Send completion event
            yield f"data: {json.dumps({'type': 'done', 'message_id': final_msg_id, 'sources': sources})}\n\n"

        except asyncio.CancelledError:
            # Handle cancellation (see next section)
            ...

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

### Key Streaming Events

#### 1. **on_chat_model_stream** - Token Generation

```python
if kind == "on_chat_model_stream":
    token = chunk.content  # Single word/character
    accumulated_response += token

    # Send to client immediately
    yield f"data: {json.dumps({'type': 'content', 'data': token})}\n\n"
```

**What client receives:**

```json
data: {"type": "content", "data": "Hello"}
data: {"type": "content", "data": " "}
data: {"type": "content", "data": "world"}
data: {"type": "content", "data": "!"}
```

#### 2. **on_chat_model_end** - Completion Metadata

```python
elif kind == "on_chat_model_end":
    # Extract token usage for billing
    total_input_tokens = output.usage_metadata.get("input_tokens", 0)
    total_output_tokens = output.usage_metadata.get("output_tokens", 0)
```

#### 3. **on_tool_end** - Tool Results

```python
elif kind == "on_tool_end" and use_user_kb:
    # Capture sources from document retrieval
    for item in output.artifact:
        sources.append({
            "source": item["metadata"].get("source"),
            "content": item["page_content"],
            "rerank_score": item.get("rerank_score")
        })
```

### Partial State Saving

**Why save partial state?**
If the user cancels the stream, we want to remember what was already generated.

```python
# Save every 512 characters OR every 3 seconds
should_flush = (
    chars_since_partial >= 512
    or (now - last_partial_time) >= 3.0
)

if should_flush:
    # Save asynchronously (don't block streaming)
    partial_save_task = asyncio.create_task(
        save_partial(request.conversation_id, accumulated_response)
    )
```

**Benefits:**

- ✅ Don't lose work if user cancels
- ✅ Non-blocking (uses asyncio.create_task)
- ✅ Periodic saves prevent memory overflow

### Final Persistence

```python
async def _persist_final(graph, config, content: str, message_id: str):
    """Save complete message to PostgreSQL checkpointer"""
    await asyncio.shield(
        graph.aupdate_state(
            config,
            {"messages": [AIMessage(content=content, id=message_id)]}
        )
    )
```

**asyncio.shield()** protects this operation from cancellation - ensures state is saved even if client disconnects.

---

## 🛑 Cancellation Handling

### What Happens When User Stops Response

```python
except asyncio.CancelledError:
    print("[stream] Client disconnected (CancelledError)")

    # 1. Save partial response to in-memory store
    if accumulated_response:
        await save_partial(request.conversation_id, accumulated_response)
        print(f"[cancel] Saved {len(accumulated_response)} chars to partial store")

    # 2. Log usage even for partial response
    log_model_usage(
        request.user_id,
        request.model,
        total_input_tokens,
        total_output_tokens,
        request.query,
        accumulated_response  # ← Partial response
    )

    # 3. Send cancellation event to client
    yield f"data: {json.dumps({'type': 'cancelled'})}\n\n"
```

### Partial Store Implementation (`app/services/partial_store.py`)

```python
# Simple in-memory dictionary
_store = {}

async def save_partial(conversation_id: str, partial_content: str):
    """Save incomplete response when user cancels"""
    _store[conversation_id] = partial_content
    print(f"[partial_store] Saved {len(partial_content)} chars for {conversation_id}")

async def get_partial(conversation_id: str) -> str | None:
    """Retrieve partial if exists"""
    return _store.get(conversation_id)

async def delete_partial(conversation_id: str):
    """Clean up after restoring"""
    if conversation_id in _store:
        del _store[conversation_id]
        print(f"[partial_store] Deleted partial for {conversation_id}")
```

### Restoration on Next Request

```python
async def _restore_partial_if_exists(graph, config, conversation_id: str):
    """
    If the previous stream was cancelled, a partial response was saved
    to the in-memory store. Restore it to LangGraph before the next turn.
    """
    partial = await get_partial(conversation_id)

    if partial:
        print(f"[restore] Found partial response for {conversation_id}, restoring...")
        try:
            # Create AI message with the partial content
            restore_id = "lc_run--" + str(uuid.uuid4())

            # Add it to LangGraph state
            await graph.aupdate_state(
                config,
                {"messages": [AIMessage(content=partial, id=restore_id)]}
            )

            # Clean up partial store
            await delete_partial(conversation_id)
            print(f"[restore] Partial restored successfully")

        except Exception as e:
            print(f"[restore] Failed to restore partial: {e}")
            await delete_partial(conversation_id)  # Clear anyway to avoid loop
```

### Why In-Memory Store Instead of Database?

```python
# ❌ DON'T do this during cancellation:
await graph.aupdate_state(...)  # May fail if connection broken

# ✅ DO this instead:
await save_partial(...)  # In-memory, always succeeds
```

**Reasons:**

1. **Cancellation = Broken Connection**: PostgreSQL connection might be unavailable
2. **Fast & Reliable**: In-memory writes never fail
3. **Two-Phase Approach**:
   - Phase 1 (cancellation): Save to memory
   - Phase 2 (next request): Restore to database

---

## 🔄 Complete Flow Examples

### Example 1: Normal Completion

```
1. User: "Write an essay about AI"
   ↓
2. Stream starts:
   data: {"type": "content", "data": "Artificial"}
   data: {"type": "content", "data": " "}
   data: {"type": "content", "data": "intelligence"}
   ...
   ↓
3. After 512 chars → save_partial() in background
   ↓
4. Stream completes
   ↓
5. _persist_final() → Save to PostgreSQL
   ↓
6. delete_partial() → Clean up memory store
   ↓
7. data: {"type": "done", "message_id": "...", "sources": [...]}
```

### Example 2: User Cancels Mid-Response

```
1. User: "Write a long essay about AI"
   ↓
2. Stream starts:
   data: {"type": "content", "data": "Artificial"}
   data: {"type": "content", "data": " "}
   data: {"type": "content", "data": "intelligence"}
   ...
   ↓
3. After 512 chars → save_partial("conv_123", "Artificial intelligence...")
   ↓
4. User clicks "Stop" button
   ↓
5. asyncio.CancelledError raised
   ↓
6. save_partial("conv_123", "Artificial intelligence has revolutionized...")
   _store["conv_123"] = "Artificial intelligence has revolutionized..."
   ↓
7. log_model_usage() with partial response
   ↓
8. yield {"type": "cancelled"}
```

### Example 3: Continuing After Cancellation

```
1. Previous request was cancelled with partial:
   _store["conv_123"] = "Artificial intelligence has revolutionized..."
   ↓
2. User sends new message: "Continue with machine learning"
   ↓
3. _restore_partial_if_exists() called
   ↓
4. Partial found: "Artificial intelligence has revolutionized..."
   ↓
5. graph.aupdate_state() adds partial as AIMessage
   ↓
6. delete_partial("conv_123") clears memory store
   ↓
7. Now conversation history includes:
   - User: "Write a long essay about AI"
   - AI: "Artificial intelligence has revolutionized..." ✅
   - User: "Continue with machine learning"
   ↓
8. Agent continues with full context!
```

### Example 4: Tool Usage During Streaming

```
1. User: "What services do you offer?"
   ↓
2. LangGraph workflow starts
   ↓
3. Agent decides to call retrieve_documents tool
   ↓
4. on_tool_end event triggered
   ↓
5. Capture sources:
   sources = [
     {"source": "services.pdf", "content": "...", "rerank_score": 0.95},
     {"source": "portfolio.pdf", "content": "...", "rerank_score": 0.87}
   ]
   ↓
6. Agent generates response using retrieved context
   ↓
7. Tokens stream to client
   ↓
8. Final event includes sources:
   data: {
     "type": "done",
     "message_id": "msg_123",
     "sources": [...]  ← Client can display these
   }
```

---

## 🎯 Key Design Decisions

### 1. **Why Async PostgreSQL Connection Pool?**

- Handles concurrent requests efficiently
- Prevents connection exhaustion
- Async operations don't block event loop

### 2. **Why Two-Phase Partial Saving?**

```
Cancellation → In-Memory Store → Next Request → PostgreSQL
```

- Safe during broken connections
- Fast and never fails
- Seamless user experience

### 3. **Why asyncio.shield() for Final Persist?**

```python
await asyncio.shield(graph.aupdate_state(...))
```

- Even if client disconnects, state is saved
- Prevents data loss
- Ensures conversation continuity

### 4. **Why Periodic Partial Saves?**

```python
every 512 chars OR every 3 seconds
```

- Balance between safety and performance
- Don't save too often (expensive)
- Don't save too rarely (risk data loss)

---

## 📊 Performance Metrics

### What Gets Logged

```python
log_model_usage(
    user_id=request.user_id,
    model=request.model,
    input_tokens=total_input_tokens,    # For billing
    output_tokens=total_output_tokens,  # For billing
    query=request.query,                # For analytics
    response=accumulated_response       # Complete or partial
)
```

**Use cases:**

- **Billing**: Track tokens per user
- **Analytics**: Most common queries
- **Quality**: Review responses
- **Debugging**: Trace issues

---

## 🔧 Troubleshooting

### Issue: Partial state not restored

**Check:**

```python
# Is partial store populated?
from app.services.partial_store import _store
print(_store)

# Is restore function called?
# Add debug logging in _restore_partial_if_exists()
```

### Issue: Connection pool exhausted

**Solution:**

```python
# Increase pool size in lifespan.py
AsyncConnectionPool(conninfo=SUPABASE_DB_URI, max_size=50)  # Was 20
```

### Issue: Streaming stops unexpectedly

**Check:**

```python
# 1. Nginx/proxy buffering
# Add to nginx config:
proxy_buffering off;

# 2. Response headers
headers={
    "X-Accel-Buffering": "no",
    "Cache-Control": "no-cache"
}
```

---

## 🚀 Summary

### Lifespan Benefits

✅ Connection pooling for performance  
✅ Automatic resource management  
✅ State persistence across restarts  
✅ Clean shutdown handling

### Streaming Benefits

✅ Real-time token-by-token delivery  
✅ Partial state preservation  
✅ Graceful cancellation handling  
✅ Source tracking and attribution

### Production-Ready Features

✅ Error handling and recovery  
✅ Token usage tracking  
✅ Multi-user support  
✅ Scalable architecture

**Result**: A robust, production-ready AI assistant! 🎉
