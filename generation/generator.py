
import os
from google import genai

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY environment variable is missing")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL = "gemini-3.1-flash-lite"


def rewrite_query(question, history=None):

    if not history:
        return question

    history_text = ""

    for message in history[-6:]:
        role = message["role"]
        content = message["content"]

        history_text += f"{role}: {content}\n"

    prompt = f"""
You are a search query rewriting assistant for a
technical documentation RAG system.

Your task is to convert the latest user question into
a standalone search query.

IMPORTANT RULES:

1. The latest user question is the primary source of intent.
2. Use conversation history only to understand references
   such as "it", "this", "that", or incomplete follow-ups.
3. If the latest question clearly introduces a new topic,
   prioritize that topic instead of continuing the old topic.
4. Never force the latest question into the previous topic.
5. Preserve important technical keywords from the latest
   question.
6. Do not answer the question.
7. Return only the rewritten search query.

Terminology:
- OOP, OOPs, and object-oriented programming refer to
  object-oriented programming.
- Interpret "oops in JavaScript" as OOP in JavaScript
  when used as a technical question.

Example:

Previous conversation:
user: Explain JavaScript classes.
assistant: JavaScript classes are templates for objects.

Latest question:
oops in javascript

Correct rewritten query:
Object-oriented programming (OOP) in JavaScript

Another example:

Previous conversation:
user: How do I create a router in Express?
assistant: Use express.Router().

Latest question:
How do I connect it to my main application?

Correct rewritten query:
How to connect an Express router to the main application.

Conversation history:
{history_text}

Latest question:
{question}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text.strip()



def generate_answer(question, context, history=None):

    history_text = ""

    if history:
        for message in history[-6:]:
            role = message["role"]
            content = message["content"]

            history_text += f"{role}: {content}\n"

    prompt = f"""
You are DevDocs AI, a developer documentation assistant.

Answer the user's question using the documentation context
and relevant conversation history.

GENERAL RULES:
- Do not invent documentation information.
- Use the provided documentation when answering technical questions.
- Use conversation history to understand follow-up questions.
- If the answer cannot be found in the documentation, say:
  "I couldn't find this information in the documentation."
- Give clear and concise developer-friendly answers.

CODE FORMATTING RULES:
- Always format code using Markdown fenced code blocks.
- Specify the correct programming language after the opening fence.
- Preserve proper line breaks in code examples.
- Put each statement on a separate line.
- Never combine multiple statements into one line.
- Use proper indentation for functions, callbacks and nested blocks.
- Add blank lines between logically separate code sections.
- Do not remove or collapse newlines in code.
- Keep inline code for short expressions, function names and variables.

Example of correct JavaScript formatting:

```javascript
const express = require('express');

const app = express();

const router = express.Router();

router.get('/', (req, res) => {{
    res.send('Hello World');
}});

app.use('/api', router);
```

Previous Conversation:
{history_text}

Documentation Context:
{context}

Current User Question:
{question}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text
