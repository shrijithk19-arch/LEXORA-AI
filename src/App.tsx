import { FormEvent, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

type Analysis = {
  response: string;
  category: string | null;
  detected_intent?: string | null;
  detected_language?: string;
  matched_regex?: string | null;
  pattern_name: string | null;
  matched_pattern: string | null;
  entities: Record<string, string | null>;
  extracted_entities?: Record<string, string | null>;
  clarification_required: boolean;
  action: string;
  action_performed?: string;
  success?: boolean;
  conversation_state?: Record<string, unknown>;
  order_details?: Record<string, string> | null;
  conversation_id?: string | null;
  language_code?: string;
  response_language?: string;
  language_detection?: Record<string, string>;
};

type Message = {
  id: number;
  role: "assistant" | "user";
  content: string;
  timestamp: string;
  orderDetails?: Record<string, string> | null;
};

const suggestions = [
  "Where is my order?",
  "Cancel my order",
  "Check refund status",
  "Delivery issue",
  "Payment problem",
  "Contact support",
];

type IconName =
  | "arrow-up"
  | "bot"
  | "check"
  | "chevron-down"
  | "help"
  | "cpu"
  | "reset"
  | "shield"
  | "sparkles"
  | "user"
  | "close";

function Icon({
  name,
  size = 16,
  className,
}: {
  name: IconName;
  size?: number;
  className?: string;
}) {
  const paths: Record<IconName, ReactNode> = {
    "arrow-up": <path d="M12 19V5m-7 7 7-7 7 7" />,
    bot: (
      <>
        <rect x="4" y="8" width="16" height="12" rx="3" />
        <path d="M12 4v4M9 13h.01M15 13h.01M9 17h6M2 13h2m16 0h2" />
      </>
    ),
    check: <path d="m5 12 4 4L19 6" />,
    "chevron-down": <path d="m6 9 6 6 6-6" />,
    help: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M9.6 9a2.5 2.5 0 1 1 4.5 1.5c-1.1 1-2.1 1.2-2.1 3M12 17h.01" />
      </>
    ),
    cpu: (
      <>
        <rect x="6" y="6" width="12" height="12" rx="2" />
        <path d="M9 9h6v6H9zM9 2v4m6-4v4M9 18v4m6-4v4M2 9h4m-4 6h4m12-6h4m-4 6h4" />
      </>
    ),
    reset: (
      <>
        <path d="M3 12a9 9 0 1 0 2.64-6.36L3 8" />
        <path d="M3 3v5h5" />
      </>
    ),
    shield: (
      <>
        <path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z" />
        <path d="m9 12 2 2 4-4" />
      </>
    ),
    sparkles: (
      <>
        <path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3Z" />
        <path d="m19 14 1.2 2.8L23 18l-2.8 1.2L19 22l-1.2-2.8L15 18l2.8-1.2L19 14ZM5 2l.8 2.2L8 5l-2.2.8L5 8l-.8-2.2L2 5l2.2-.8L5 2Z" />
      </>
    ),
    user: (
      <>
        <circle cx="12" cy="8" r="4" />
        <path d="M5 21a7 7 0 0 1 14 0" />
      </>
    ),
    close: <path d="m18 6-12 12M6 6l12 12" />,
  };

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={className}
    >
      {paths[name]}
    </svg>
  );
}

async function requestApi<T>(path: string, payload?: object): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: payload ? "POST" : "GET",
    headers: payload ? { "Content-Type": "application/json" } : undefined,
    body: payload ? JSON.stringify(payload) : undefined,
  });
  if (!response.ok) {
    throw new Error(`The support service returned ${response.status}.`);
  }
  return response.json() as Promise<T>;
}

function App() {
  const [activePage, setActivePage] = useState<"assistant" | "intelligence">(
    "assistant",
  );
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [selectedLanguage, setSelectedLanguage] = useState("Auto Detect");
  const [conversationId, setConversationId] = useState(() => crypto.randomUUID());
  const messagesEnd = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function sendMessage(rawMessage: string) {
    const message = rawMessage.trim();
    if (!message || loading) return;
    setDraft("");
    setError("");
    setMessages((current) => [
      ...current,
      { id: Date.now(), role: "user", content: message, timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) },
    ]);
    setLoading(true);
    try {
      const result = await requestApi<Analysis>("/api/v1/predict", {
        message,
        conversation_id: conversationId,
        selected_language: selectedLanguage === "Auto Detect" ? null : selectedLanguage,
      });
      setAnalysis(result);
      setMessages((current) => [
        ...current,
        { id: Date.now() + 1, role: "assistant", content: result.response, timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }), orderDetails: result.order_details },
      ]);
    } catch (requestError) {
      const friendlyError =
        requestError instanceof Error
          ? `${requestError.message} Check that the backend is running.`
          : "LEXORA couldn't connect to the support service. Please try again.";
      setError(friendlyError);
      setMessages((current) => [
        ...current,
        { id: Date.now() + 1, role: "assistant", content: friendlyError, timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) },
      ]);
    } finally {
      setLoading(false);
    }
  }

  async function resetConversation() {
    setError("");
    try {
      await requestApi("/api/v1/conversation/reset", {
        conversation_id: conversationId,
      });
      setMessages([]);
      setAnalysis(null);
      setConversationId(crypto.randomUUID());
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to reset the conversation.",
      );
    }
  }

  function changeLanguage(language: string) {
    setSelectedLanguage(language);
    if (language === "Auto Detect") {
      setError("");
      return;
    }
    const switchMessage =
      language === "English"
        ? "Switch to English"
        : `Switch to ${language}`;
    void sendMessage(switchMessage);
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void sendMessage(draft);
  }

  return (
    <main className="app-shell">
      <aside className="sidebar glass-panel">
        <a className="brand" href="#" aria-label="LEXORA home">
          <span className="brand-mark"><Icon name="sparkles" size={19} /></span>
          <span>LEXORA<span className="brand-ai"> AI</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="main-nav" aria-label="Main navigation">
          <button
            className={activePage === "assistant" ? "nav-item active" : "nav-item"}
            onClick={() => setActivePage("assistant")}
          >
            <Icon name="bot" size={18} /> AI Assistant
          </button>
          <button
            className={activePage === "intelligence" ? "nav-item active" : "nav-item"}
            onClick={() => setActivePage("intelligence")}
          >
            <Icon name="cpu" size={18} /> NLP Intelligence
          </button>
        </nav>
        <div className="sidebar-bottom">
          <div className="privacy-note">
            <Icon name="shield" size={17} />
            <span>Regex-powered<br />Private by design</span>
          </div>
          <div className="profile">
            <div className="avatar">S</div>
            <div><strong>Support demo</strong><small>Local workspace</small></div>
            <Icon name="chevron-down" size={16} className="profile-chevron" />
          </div>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="breadcrumb">LEXORA <span>/</span> {activePage === "assistant" ? "AI Assistant" : "NLP Intelligence"}</div>
          <div className="topbar-actions">
            <label className="language-select">
              <span>Language</span>
              <select
                value={selectedLanguage}
                onChange={(event) => changeLanguage(event.target.value)}
              >
                <option>Auto Detect</option>
                <option>English</option>
                <option>Tamil</option>
                <option>Kannada</option>
                <option>Hindi</option>
              </select>
            </label>
            <div className="online-indicator"><i /> Regex engine online</div>
          </div>
        </header>

        {activePage === "assistant" ? (
          <section className="assistant-view">
            <div className="chat-heading">
              <div>
                <div className="eyebrow"><span className="eyebrow-dot" /> CUSTOMER CARE</div>
                <h1>Your support, <span>simplified.</span></h1>
                <p>Ask a question and I’ll find the right answer.</p>
              </div>
              <button
                className="icon-button reset-button"
                onClick={() => void resetConversation()}
                title="Reset conversation"
                aria-label="Reset conversation"
              >
                <Icon name="reset" size={16} /><span>New chat</span>
              </button>
            </div>

            <div className="chat-panel glass-panel">
              <div className="conversation">
                {messages.length === 0 ? (
                  <div className="welcome">
                    <div className="welcome-icon"><Icon name="sparkles" size={22} /></div>
                    <h2>Hi there. How can I help?</h2>
                    <p>Choose a suggested question or type your own below.</p>
                    <div className="suggestions">
                      {suggestions.map((suggestion) => (
                        <button key={suggestion} onClick={() => void sendMessage(suggestion)}>
                          {suggestion}<Icon name="arrow-up" size={14} />
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="message-list">
                    {messages.map((message) => (
                      <article
                        key={message.id}
                        className={`message-row ${message.role === "user" ? "from-user" : ""}`}
                      >
                        {message.role === "assistant" && <div className="message-avatar"><Icon name="sparkles" size={15} /></div>}
                        <div className="message-content">
                          <span className="message-sender">{message.role === "assistant" ? "LEXORA" : "YOU"}</span>
                          <p>{message.content}</p>
                          {message.orderDetails && (
                            <div className="order-detail-card">
                              {Object.entries(message.orderDetails).map(([name, value]) => (
                                <div key={name}>
                                  <span>{name.replaceAll("_", " ")}</span>
                                  <strong>{value}</strong>
                                </div>
                              ))}
                            </div>
                          )}
                          <time>{message.timestamp}</time>
                        </div>
                        {message.role === "user" && <div className="user-avatar"><Icon name="user" size={15} /></div>}
                      </article>
                    ))}
                    {loading && (
                      <div className="message-row">
                        <div className="message-avatar"><Icon name="sparkles" size={15} /></div>
                        <div className="typing-indicator" aria-label="LEXORA is responding">
                          <i /><i /><i />
                        </div>
                      </div>
                    )}
                    <div ref={messagesEnd} />
                  </div>
                )}
              </div>
              {error && <div className="error-banner"><Icon name="help" size={15} />{error}<button onClick={() => setError("")} aria-label="Dismiss error"><Icon name="close" size={14} /></button></div>}
              <form className="composer" onSubmit={submit}>
                <textarea
                  value={draft}
                  onChange={(event) => setDraft(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" && !event.shiftKey) {
                      event.preventDefault();
                      if (draft.trim() && !loading) {
                        void sendMessage(draft);
                      }
                    }
                  }}
                  placeholder="Ask anything about your order..."
                  aria-label="Type your support question"
                  disabled={loading}
                  rows={1}
                />
                <span className="composer-hint">Enter to send</span>
                <button className="send-button" type="submit" disabled={!draft.trim() || loading} aria-label="Send message">
                  <Icon name="arrow-up" size={18} />
                </button>
              </form>
              <div className="chat-disclaimer"><Icon name="shield" size={13} /> Responses are generated by LEXORA’s regex support engine.</div>
            </div>
          </section>
        ) : (
          <section className="intelligence-view">
            <div className="eyebrow"><span className="eyebrow-dot" /> TRANSPARENT BY DESIGN</div>
            <h1>NLP <span>Intelligence</span></h1>
            <p className="page-description">Inspect how LEXORA recognizes questions and extracts information.</p>
            <div className="dashboard-grid">
              <div className="dashboard-card glass-panel">
                <div className="card-title"><span className="card-icon"><Icon name="cpu" size={17} /></span><div><h2>Latest analysis</h2><p>Live result from your last message</p></div></div>
                {analysis ? (
                  <div className="analysis-content">
                    <div className="metric-row"><span>Detected language</span><strong className="tag-value">{analysis.detected_language ?? "English"}</strong></div>
                    <div className="metric-row"><span>Detected intent</span><strong className={analysis.detected_intent ? "tag-value" : "muted-value"}>{analysis.detected_intent ?? analysis.category ?? "No match"}</strong></div>
                    <div className="metric-row"><span>Pattern identifier</span><strong>{analysis.pattern_name ?? "—"}</strong></div>
                    <div className="metric-row"><span>Match status</span><strong className={analysis.success === false ? "needs-clarification" : "tag-value"}>{analysis.success === false ? "No valid match" : "Matched"}</strong></div>
                    <div className="metric-row"><span>Selected action</span><strong>{(analysis.action_performed ?? analysis.action ?? "").replaceAll("_", " ")}</strong></div>
                    <div className="metric-row"><span>Clarification needed</span><strong className={analysis.clarification_required ? "needs-clarification" : "tag-value"}>{analysis.clarification_required ? "Yes" : "No"}</strong></div>
                    <div className="metric-row"><span>Next action</span><strong>{analysis.action.replaceAll("_", " ")}</strong></div>
                    <div className="pattern-inspector">
                      <details>
                        <summary><span>Inspect matched regex</span><Icon name="chevron-down" size={15} /></summary>
                        <pre>{analysis.matched_regex ?? analysis.matched_pattern ?? "No regex matched this message."}</pre>
                      </details>
                    </div>
                    <div className="entity-section">
                      <h3>Extracted entities</h3>
                      {Object.entries(analysis.extracted_entities ?? analysis.entities ?? {}).map(([name, value]) => (
                        <div className="entity-row" key={name}><span>{name.replaceAll("_", " ")}</span><code>{value ?? "—"}</code></div>
                      ))}
                    </div>
                    <div className="backend-response"><h3>Backend response</h3><p>{analysis.response}</p></div>
                    {analysis.conversation_state && (
                      <div className="entity-section">
                        <h3>Conversation state</h3>
                        {Object.entries(analysis.conversation_state).map(([name, value]) => (
                          <div className="entity-row" key={name}>
                            <span>{name.replaceAll("_", " ")}</span>
                            <code>{typeof value === "string" ? value : value == null ? "—" : String(value)}</code>
                          </div>
                        ))}
                      </div>
                    )}
                    {analysis.order_details && (
                      <div className="entity-section">
                        <h3>Order lookup result</h3>
                        {Object.entries(analysis.order_details).map(([name, value]) => (
                          <div className="entity-row" key={name}><span>{name.replaceAll("_", " ")}</span><code>{value}</code></div>
                        ))}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="empty-analysis">                  <div><Icon name="help" size={20} /></div><strong>Nothing to inspect yet</strong><p>Send a message in AI Assistant to see its regex analysis here.</p><button onClick={() => setActivePage("assistant")}>Open AI Assistant <Icon name="arrow-up" size={14} /></button></div>
                )}
              </div>
              <div className="dashboard-side">
                <div className="info-card glass-panel">
                  <div className="card-title"><span className="card-icon green"><Icon name="check" size={17} /></span><div><h2>How recognition works</h2><p>Rule-based, easy to explain</p></div></div>
                  <ol className="steps">
                    <li><span>01</span><div><strong>Normalize</strong><p>Extra whitespace is collapsed before matching.</p></div></li>
                    <li><span>02</span><div><strong>Match</strong><p>Ordered, case-insensitive regular expressions select an FAQ category.</p></div></li>
                    <li><span>03</span><div><strong>Respond</strong><p>The backend returns a predefined answer or asks for order details.</p></div></li>
                  </ol>
                </div>
                <div className="privacy-card glass-panel"><Icon name="shield" size={18} /><div><strong>Demo-safe order data</strong><p>Lookups use the local JSON demo database. Cancellation is simulation-only.</p></div></div>
              </div>
            </div>
          </section>
        )}
        <footer className="app-footer"><span>LEXORA AI <b>·</b> Regex-based customer support</span><span>DEMO ENVIRONMENT</span></footer>
      </section>
    </main>
  );
}

export default App;
