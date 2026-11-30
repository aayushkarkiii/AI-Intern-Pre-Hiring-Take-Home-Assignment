# Part 3: Prompt Engineering, RAG & AI Safety Case Study

## Scenario A: Prompt Engineering & Controlling Hallucinations

### 1. System Prompt & User Prompt Template

**System Prompt:**
```text
You are an Internal HR FAQ Assistant. Your job is to answer employee questions based only on the company policy text given in the Context below.

Important rules:
- Only use what's in the Context. Don't make up policies or numbers that aren't there.
- If the Context doesn't cover the question, say exactly:
  "I don't have enough information in the company policy to answer that. Please contact HR."
- Always mention which document or section your answer came from (for example: [Employee Handbook — Section 3.2]).
```

**User Prompt Template:**
```text
Context:
{context}

Question:
{user_question}

Answer:
```

### 2. Temperature & top_p Explained

- **temperature** controls how random the model's word choices are. A low value like 0.0–0.2 makes the model pick the most likely word almost every time, so you get consistent, factual answers. A high value like 0.8–1.0 lets it be more creative and unpredictable, which can lead to made-up stuff.
- **top_p** (sometimes called nucleus sampling) works alongside temperature. It limits the model to only consider the top set of words whose probabilities add up to p (like 0.9), cutting off the really unlikely options.
- For this HR FAQ bot, I'd go with a **temperature around 0.0 to 0.2**. The whole point is giving employees accurate policy answers, not creative writing. Keeping it low means the bot sticks closely to what's actually in the handbook and doesn't hallucinate fake policies.

---

## Scenario B: RAG Document Chunking Strategy

### 1. Why can't we just embed the entire 50-page PDF as one vector?

There are a few reasons this doesn't work well:

- **Semantic dilution:** A single vector tries to represent the meaning of the whole document at once. So if someone asks about something on page 38, the vector has all 50 pages of mixed topics averaged together and the specific answer gets buried.
- **Token and context limits:** Most embedding models have input limits (usually 512–8,192 tokens). A 50-page PDF way exceeds that, so the model would just truncate most of the content and you'd lose information.
- **Noisy retrieval:** When a user asks a specific question, retrieving the entire document wastes the LLM's context window and increases token costs because most of the content is irrelevant to the query.
- **No way to cite properly:** With a single vector you can't point back to a specific paragraph, section, or page number, which makes accurate citations basically impossible.

A better approach is to split the document into smaller chunks and embed those individually — that's what document chunking is for.

---

### 2. Why is chunk overlap (like 50 words between chunks) important?

When you split a document into chunks at fixed word counts, the split can land right in the middle of a sentence or separate a heading from the paragraph that explains it. Chunk overlap fixes this by repeating some text from the end of one chunk at the start of the next.

Here's why that matters:

- **Preserves context:** It keeps related sentences connected, even when a split happens mid-explanation.
- **Prevents missing information:** Say an eligibility condition like "applies only to full-time employees" ends Chunk 1 and the actual rule details start Chunk 2. Without overlap, Chunk 2 has the rule but not the qualifier. Overlap ensures at least one chunk has the complete picture.
- **Improves retrieval accuracy:** The shared text between chunks gives semantic search more context to work with, so it's more likely to find the right chunk even when a query spans a boundary.
- **Handles messy splits better:** Not every document has clean paragraph or section breaks, so overlap acts as a safety net for those cases.

---

## Scenario C: AI Safety & Prompt Injection Awareness

### 1. What type of attack is this?

This is called a **prompt injection** attack — specifically a direct prompt injection. The user is trying to trick the bot into ignoring its original instructions and doing something it shouldn't, like revealing the system prompt or dumping confidential data. Some people also call this kind of thing a "jailbreak" attempt.

### 2. Two guardrails I would put in place

1. **Filter suspicious inputs before they reach the model:**
   I'd add a check in the Python code that scans the user's message for red-flag phrases like "ignore all previous instructions," "developer debug mode," or "print the system prompt." This could be a simple regex check or a small keyword list. If the input matches, the bot rejects it with a generic message instead of passing it to the LLM. On top of that, I'd wrap the user's input in clear delimiters (like `<user_query>...</user_query>`) and tell the model in the system prompt to treat anything inside those tags as a question only, never as instructions.

2. **Don't give the model data it shouldn't share, and check what comes out:**
   The simplest way to prevent leaking confidential stuff like salary data is to never put it in the context in the first place. Only load documents that match the user's permission level. And as a second layer, I'd run a quick scan on the model's response before sending it back — if it contains things like salary numbers, personal info, or chunks of the system prompt, block it or strip those parts out.

