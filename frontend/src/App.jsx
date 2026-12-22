
import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");

  const [messages, setMessages] = useState([
    {
      role: "bot",
      text: "Hello! I'm your KLH Academic Rules Assistant. Ask me anything about KLH University academic regulations.",
      sources: []
    }
  ]);

  const [loading, setLoading] = useState(false);

  async function sendMessage() {
    const text = question.trim();

    if (!text || loading) return;

    setMessages(old => [
      ...old,
      { role: "user", text }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8001/api/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            question: text
          })
        }
      );

      const data = await response.json();

      setMessages(old => [
        ...old,
        {
          role: "bot",
          text: data.answer || "No response received.",
          sources: (data.page_numbers || []).map(page => ({
            document: "KLH Academic Rules PDF",
            page: page
          }))
        }
      ]);

    } catch (error) {
      setMessages(old => [
        ...old,
        {
          role: "bot",
          text: "Cannot connect to backend. Check your server.",
          sources: []
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">

      <aside className="sidebar">
        <h2>KLH Assistant</h2>
        <p>Academic Rules Support</p>

        <hr />

        <h3>Suggested Questions</h3>

        {[
          "What is the minimum attendance requirement?",
          "How many credits do I need to graduate?",
          "What are supplementary exams?",
          "How do I apply for course withdrawal?"
        ].map(item => (
          <button
            className="suggestion"
            key={item}
            onClick={() => setQuestion(item)}
          >
            {item}
          </button>
        ))}
      </aside>

      <main className="chat">

        <header>
          <h1>KLH Academic Rules Assistant</h1>
          <p>
            Ask questions about KLH University academic regulations.
          </p>
        </header>

        <section className="messages">

          {messages.map((msg, index) => (
            <div
              className={`message ${msg.role}`}
              key={index}
            >
              <strong>
                {msg.role === "bot"
                  ? "KLH Assistant"
                  : "You"}
              </strong>

              <p>{msg.text}</p>

              {msg.role === "bot" &&
                msg.sources &&
                msg.sources.length > 0 && (

                <div className="sources">

                  <strong>
                    Source: KLH Academic Regulations PDF
                  </strong>

                  {msg.sources.map((source, i) => (
                    <div
                      className="source-item"
                      key={i}
                    >
                      📄 {source.document} — Page {source.page}
                    </div>
                  ))}

                </div>
              )}

            </div>
          ))}

          {loading && (
            <div className="message bot">
              KLH Assistant is thinking...
            </div>
          )}

        </section>

        <div className="input-area">

          <input
            type="text"
            value={question}
            onChange={e => setQuestion(e.target.value)}
            onKeyDown={e =>
              e.key === "Enter" && sendMessage()
            }
            placeholder="Ask your academic question..."
          />

          <button
            onClick={sendMessage}
            disabled={loading}
          >
            Send
          </button>

        </div>

      </main>

    </div>
  );
}

export default App;
