
import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("search");

  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(
        localStorage.getItem("hybrid_search_history") || "[]"
      );
    } catch {
      return [];
    }
  });

  useEffect(() => {
    localStorage.setItem(
      "hybrid_search_history",
      JSON.stringify(history)
    );
  }, [history]);

  async function handleSearch(searchQuery = query) {
    if (!searchQuery.trim() || loading) return;

    setQuery(searchQuery);
    setActiveTab("search");
    setLoading(true);
    setResult(null);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/search`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            query: searchQuery.trim()
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setResult(data);

      const historyItem = {
        id: Date.now(),
        query: searchQuery.trim(),
        timestamp: new Date().toISOString(),
        sourceCount: data.sources?.length || 0,
        answer: data.answer || ""
      };

      setHistory(previous => [
        historyItem,
        ...previous
      ].slice(0, 50));

    } catch (err) {
      setError(err.message || "Unable to connect to backend.");
    } finally {
      setLoading(false);
    }
  }

  function clearHistory() {
    setHistory([]);
  }

  const totalSearches = history.length;

  const uniqueQueries = new Set(
    history.map(item => item.query.toLowerCase().trim())
  ).size;

  const totalSources = history.reduce(
    (total, item) => total + item.sourceCount,
    0
  );

  function formatDate(timestamp) {
    return new Date(timestamp).toLocaleString();
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>Hybrid<span>Search</span></h2>

        <button
          className={`nav-item ${activeTab === "search" ? "active" : ""}`}
          onClick={() => setActiveTab("search")}
        >
          ⌕ Search
        </button>

        <button
          className={`nav-item ${activeTab === "history" ? "active" : ""}`}
          onClick={() => setActiveTab("history")}
        >
          ◷ History
        </button>

        <button
          className={`nav-item ${activeTab === "analytics" ? "active" : ""}`}
          onClick={() => setActiveTab("analytics")}
        >
          ▤ Analytics
        </button>

        <div className="sidebar-bottom">
          <p>AI Research Assistant</p>
          <small>Hybrid RAG Engine v1.0</small>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">AI POWERED KNOWLEDGE BASE</p>
            <h1>
              {activeTab === "search" && "Intelligent Search"}
              {activeTab === "history" && "Search History"}
              {activeTab === "analytics" && "Search Analytics"}
            </h1>
          </div>

          <div className="status">● System Online</div>
        </header>

        {activeTab === "search" && (
          <>
            <section className="hero">
              <p className="eyebrow">YOUR TECHNICAL ASSISTANT</p>

              <h2>
                Find answers. <span>Not just documents.</span>
              </h2>

              <p className="hero-description">
                Search technical documentation using semantic
                and keyword retrieval, powered by AI.
              </p>

              <div className="search-box">
                <input
                  type="text"
                  placeholder="Ask anything about Python, React, FastAPI..."
                  value={query}
                  onChange={e => setQuery(e.target.value)}
                  onKeyDown={e => {
                    if (e.key === "Enter") handleSearch();
                  }}
                />

                <button
                  onClick={() => handleSearch()}
                  disabled={loading}
                >
                  {loading ? "Searching..." : "Search →"}
                </button>
              </div>

              <div className="suggestions">
                <span>Try:</span>

                <button onClick={() => setQuery("How does FastAPI work?")}>
                  How does FastAPI work?
                </button>

                <button onClick={() => setQuery("What are embeddings?")}>
                  What are embeddings?
                </button>
              </div>
            </section>

            <section className="results">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">KNOWLEDGE RETRIEVAL</p>
                  <h2>Search Results</h2>
                </div>

                <span className="result-count">
                  {result
                    ? `${result.sources?.length || 0} sources`
                    : "Ready to search"}
                </span>
              </div>

              {loading && (
                <div className="empty-state">
                  <h3>Searching your knowledge base...</h3>
                  <p>Retrieving documents and generating your answer.</p>
                </div>
              )}

              {error && (
                <div className="result-card">
                  <h3>Something went wrong</h3>
                  <p>{error}</p>
                </div>
              )}

              {!loading && !error && !result && (
                <div className="empty-state">
                  <div className="empty-icon">⌕</div>
                  <h3>Your answers start here</h3>
                  <p>Enter a question above to search your documents.</p>
                </div>
              )}

              {result && (
                <>
                  <article className="result-card">
                    <div className="result-top">
                      <span className="source-tag">
                        AI GENERATED ANSWER
                      </span>
                    </div>

                    <h3>Your Answer</h3>
                    <p className="answer-text">{result.answer}</p>
                  </article>

                  <div className="section-heading source-heading">
                    <div>
                      <p className="eyebrow">RETRIEVED DOCUMENTS</p>
                      <h2>Sources</h2>
                    </div>
                  </div>

                  {result.sources?.map((source, index) => (
                    <article className="result-card" key={index}>
                      <div className="result-top">
                        <span className="source-tag">
                          Source {source.source_id}
                        </span>
                      </div>

                      <h3>{source.filename}</h3>
                      <p>Chunk number: {source.chunk_index}</p>
                    </article>
                  ))}
                </>
              )}
            </section>
          </>
        )}

        {activeTab === "history" && (
          <section className="dashboard-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">PREVIOUS ACTIVITY</p>
                <h2>Your Recent Searches</h2>
              </div>

              {history.length > 0 && (
                <button className="clear-button" onClick={clearHistory}>
                  Clear History
                </button>
              )}
            </div>

            {history.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">◷</div>
                <h3>No search history yet</h3>
                <p>Your successful searches will appear here.</p>
              </div>
            ) : (
              history.map(item => (
                <article className="history-card" key={item.id}>
                  <div>
                    <h3>{item.query}</h3>
                    <p>{formatDate(item.timestamp)}</p>
                    <small>
                      {item.sourceCount} sources retrieved
                    </small>
                  </div>

                  <button
                    className="history-button"
                    onClick={() => handleSearch(item.query)}
                  >
                    Search Again →
                  </button>
                </article>
              ))
            )}
          </section>
        )}

        {activeTab === "analytics" && (
          <section className="dashboard-section">
            <p className="eyebrow">YOUR SEARCH ACTIVITY</p>
            <h2>Analytics Overview</h2>

            <div className="analytics-grid">
              <div className="analytics-card">
                <p>Total Searches</p>
                <h2>{totalSearches}</h2>
                <small>Successful searches</small>
              </div>

              <div className="analytics-card">
                <p>Unique Queries</p>
                <h2>{uniqueQueries}</h2>
                <small>Different questions asked</small>
              </div>

              <div className="analytics-card">
                <p>Sources Retrieved</p>
                <h2>{totalSources}</h2>
                <small>Total source results across searches</small>
              </div>
            </div>

            <div className="section-heading analytics-heading">
              <div>
                <p className="eyebrow">RECENT ACTIVITY</p>
                <h2>Latest Searches</h2>
              </div>
            </div>

            {history.length === 0 ? (
              <div className="empty-state">
                <h3>No analytics available</h3>
                <p>Perform some searches to see your statistics.</p>
              </div>
            ) : (
              history.slice(0, 5).map(item => (
                <div className="history-card" key={item.id}>
                  <div>
                    <h3>{item.query}</h3>
                    <p>{formatDate(item.timestamp)}</p>
                  </div>
                  <span className="score">
                    {item.sourceCount} sources
                  </span>
                </div>
              ))
            )}
          </section>
        )}

        <footer>
          Hybrid RAG Search Engine · Built with React and FastAPI
        </footer>
      </main>
    </div>
  );
}

export default App;
