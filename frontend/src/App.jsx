import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import Prism from "prismjs";
import "prismjs/components/prism-javascript";
import "prismjs/components/prism-typescript";
import "prismjs/components/prism-jsx";
import { useState, useEffect, useRef } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL;

function ensureMultilineCode(rawCode) {
  if (rawCode.includes("\n")) return rawCode;

  return rawCode
    .replace(
      /\s*\.\s*(route|get|post|put|patch|delete|all|use)\s*\(/g,
      "\n  .$1("
    )
    .replace(/;\s*(?=(const|let|var|router|app)\b)/g, ";\n\n")
    .replace(/;\s*/g, ";\n")
    .replace(/\{\s*/g, "{\n  ")
    .replace(/\s*\}\s*\)/g, "\n})")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function CodeBlock({ codeString, language }) {
  const [copied, setCopied] = useState(false);

  const formattedCode = ensureMultilineCode(codeString);
  const langKey = (language || "javascript").toLowerCase();

  const prismLang =
    langKey === "js"
      ? Prism.languages.javascript
      : langKey === "ts"
      ? Prism.languages.typescript
      : Prism.languages[langKey] || Prism.languages.javascript;

  const highlightedHtml = Prism.highlight(
    formattedCode,
    prismLang,
    langKey
  );

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(formattedCode);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch (err) {
      console.error("Failed to copy code:", err);
    }
  }

  return (
    <div className="code-block-wrapper">
      <button
        type="button"
        className="copy-code-button"
        onClick={handleCopy}
      >
        {copied ? "Copied!" : "Copy"}
      </button>

      <pre
        style={{
          display: "block",
          width: "100%",
          maxWidth: "100%",
          background: "#0f172a",
          backgroundColor: "#0f172a",
          color: "#e2e8f0",
          padding: "16px",
          paddingRight: "72px",
          borderRadius: "8px",
          overflowX: "auto",
          whiteSpace: "pre",
          margin: 0,
          lineHeight: "1.6",
          fontSize: "14px",
          fontFamily: "monospace",
        }}
      >
        <code
          style={{
            display: "block",
            whiteSpace: "pre",
            background: "transparent",
            backgroundColor: "transparent",
            color: "#e2e8f0",
            fontFamily: "inherit",
          }}
          dangerouslySetInnerHTML={{ __html: highlightedHtml }}
        />
      </pre>
    </div>
  );
}

function App() {
  const [question, setQuestion] = useState("");

  const [messages, setMessages] = useState(() => {
    try {
      const savedMessages = localStorage.getItem(
        "devdocs-chat-history"
      );

      return savedMessages ? JSON.parse(savedMessages) : [];
    } catch (error) {
      console.error("Failed to load chat history:", error);
      return [];
    }
  });

  const [loading, setLoading] = useState(false);

  const latestUserMessageRef = useRef(null);
  const textareaRef = useRef(null);

  // Save chat history to localStorage
  useEffect(() => {
    try {
      localStorage.setItem(
        "devdocs-chat-history",
        JSON.stringify(messages)
      );
    } catch (error) {
      console.error("Failed to save chat history:", error);
    }
  }, [messages]);

  // Find the latest user question
  const latestUserMessageIndex = messages.reduce(
    (lastIndex, message, index) =>
      message.role === "user" ? index : lastIndex,
    -1
  );

  // Scroll to the latest user question
  useEffect(() => {
    latestUserMessageRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  }, [messages, loading]);

  function adjustTextareaHeight() {
    const el = textareaRef.current;
    if (!el) return;

    el.style.height = "auto";

    const maxHeight = 220;
    const nextHeight = Math.min(el.scrollHeight, maxHeight);

    el.style.height = `${nextHeight}px`;
    el.style.overflowY =
      el.scrollHeight > maxHeight ? "auto" : "hidden";
  }

  useEffect(() => {
    adjustTextareaHeight();
  }, [question]);

  async function askQuestion() {
    if (!question.trim() || loading) return;

    const userQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userQuestion,
          history: messages.map((message) => ({
            role: message.role,
            content: message.content,
          })),
        }),
      });

      if (!response.ok) {
        throw new Error("API request failed");
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);
    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "Unable to connect to DevDocs AI. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function clearChat() {
    setMessages([]);
    setQuestion("");
  }

  return (
    <div className="app-container">
      <header className="chat-header">
        <div className="brand-header">
          <img
            src="/DevDocsAI.svg"
            alt="DevDocs AI brand mark"
            className="brand-logo"
          />

          <div>
            <h1>DevDocs AI</h1>
            <p>Developer Documentation Assistant</p>
          </div>
        </div>

        <button
          className="clear-button"
          onClick={clearChat}
        >
          Clear chat
        </button>
      </header>

      <main className="chat-area">
        {messages.length === 0 && (
          <div className="welcome-screen">
            <h2>Welcome to DevDocs AI</h2>

            <p>
              Ask questions about Node.js, Express, JavaScript,
              React, TypeScript, MongoDB, Mongoose, Python and
              FastAPI documentation.
            </p>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`message ${message.role}`}
            ref={
              index === latestUserMessageIndex
                ? latestUserMessageRef
                : null
            }
          >
            <strong>
              {message.role === "user"
                ? "You"
                : "DevDocs AI"}
            </strong>

            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                pre({ children }) {
                  return <>{children}</>;
                },

                code({ children, className, ...props }) {
                  const match = /language-(\w+)/.exec(
                    className || ""
                  );

                  const codeString = String(children).replace(
                    /\n$/,
                    ""
                  );

                  if (match || codeString.includes("\n")) {
                    return (
                      <CodeBlock
                        codeString={codeString}
                        language={
                          match ? match[1] : "javascript"
                        }
                      />
                    );
                  }

                  return (
                    <code
                      className="inline-code"
                      {...props}
                    >
                      {children}
                    </code>
                  );
                },
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        ))}

        {loading && (
          <div className="message assistant">
            <strong>DevDocs AI</strong>
            <p>Thinking...</p>
          </div>
        )}
      </main>

      <form
        className="input-area"
        onSubmit={(e) => {
          e.preventDefault();
          askQuestion();
        }}
      >
        <textarea
          ref={textareaRef}
          rows={1}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              askQuestion();
            }
          }}
          placeholder="Ask DevDocs AI"
          disabled={loading}
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
        >
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>
    </div>
  );
}

export default App;
