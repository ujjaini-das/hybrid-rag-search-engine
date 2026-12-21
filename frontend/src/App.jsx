

import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001";

  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const [evaluationResults, setEvaluationResults] = useState([]);
  const [evaluationLoading, setEvaluationLoading] = useState(true);
  const [evaluationError, setEvaluationError] = useState("");

  const [evaluationMetadata, setEvaluationMetadata] = useState({
    numberOfQueries: 0,
    corpusSize: 0,
    evaluationDate: ""
  });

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

  useEffect(() => {
    async function fetchEvaluationResults() {
      try {
        setEvaluationLoading(true);
        setEvaluationError("");

        const response = await fetch(
          `${API_BASE_URL}/api/evaluation`
        );

        if (!response.ok) {
          throw new Error(
            `Unable to fetch evaluation results. Status: ${response.status}`
          );
        }

        const data = await response.json();

        if (!data.results) {
          throw new Error("Invalid evaluation response format.");
        }

        setEvaluationMetadata({
          numberOfQueries: data.number_of_queries,
          corpusSize: data.corpus_size,
          evaluationDate: data.evaluation_date
        });

        const methods = [
          {
            key: "semantic_search",
            name: "Semantic Search"
          },
          {
            key: "bm25_search",
            name: "BM25 Search"
          },
          {
            key: "hybrid_search",
            name: "Hybrid RRF"
          },
          {
            key: "hybrid_search_with_reranking",
            name: "Hybrid + CrossEncoder"
          }
        ];

        const formattedResults = methods.map(method => {
          const methodResult = data.results[method.key];

          if (!methodResult) {
            throw new Error(
              `Missing evaluation results for ${method.name}`
            );
          }

          return {
            name: method.name,
            precision: methodResult.metrics.Precision["1"].toFixed(4),
            recall: methodResult.metrics.Recall["3"].toFixed(4),
            ndcg: methodResult.metrics.nDCG["3"].toFixed(4),
            mrr: methodResult.metrics.MRR.toFixed(4),
            average: methodResult.latency.average_seconds,
            p95: methodResult.latency.p95_seconds
          };
        });

        setEvaluationResults(formattedResults);

      } catch (err) {
        setEvaluationError(
          err.message || "Unable to load evaluation results."
        );
      } finally {
        setEvaluationLoading(false);
      }
    }

    fetchEvaluationResults();
  }, [API_BASE_URL]);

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

  const bestAverageLatency = Math.max(
    ...evaluationResults.map(item => item.average),
    0
  );

  function formatLatency(value) {
    if (value < 0.001) {
      return `${(value * 1000).toFixed(3)} ms`;
    }

    return `${value.toFixed(4)} s`;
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

            <section className="evaluation-section">

              <p className="eyebrow">RETRIEVAL SYSTEM BENCHMARK</p>
              <h2>Evaluation Dashboard</h2>

              <p className="evaluation-intro">
                Performance comparison of four retrieval strategies
                evaluated using {evaluationMetadata.numberOfQueries} queries
                across {evaluationMetadata.corpusSize} technical documents.
              </p>

              {evaluationLoading && (
                <div className="empty-state">
                  <h3>Loading evaluation results...</h3>
                  <p>Fetching benchmark data from FastAPI.</p>
                </div>
              )}

              {evaluationError && (
                <div className="result-card">
                  <h3>Unable to load evaluation results</h3>
                  <p>{evaluationError}</p>
                  <button
                    onClick={() => window.location.reload()}
                  >
                    Retry
                  </button>
                </div>
              )}

              {!evaluationLoading &&
                !evaluationError &&
                evaluationResults.length > 0 && (
                  <>
                    <span className="evaluation-badge">
                      ✓ Benchmark evaluation report
                    </span>

                    <div className="evaluation-grid">
                      <div className="evaluation-card">
                        <p>Evaluation Queries</p>
                        <h3>{evaluationMetadata.numberOfQueries}</h3>
                        <small>Unique test queries</small>
                      </div>

                      <div className="evaluation-card">
                        <p>Source Documents</p>
                        <h3>{evaluationMetadata.corpusSize}</h3>
                        <small>Technical documents</small>
                      </div>

                      <div className="evaluation-card">
                        <p>Best Precision@1</p>
                        <h3>
                          {(Math.max(
                            ...evaluationResults.map(
                              item => Number(item.precision)
                            )
                          ) * 100).toFixed(2)}%
                        </h3>
                        <small>Highest measured result</small>
                      </div>

                      <div className="evaluation-card">
                        <p>Best MRR</p>
                        <h3>
                          {Math.max(
                            ...evaluationResults.map(
                              item => Number(item.mrr)
                            )
                          ).toFixed(4)}
                        </h3>
                        <small>Highest measured result</small>
                      </div>
                    </div>

                    <div className="evaluation-panel">
                      <h3>Retrieval Quality Comparison</h3>

                      <table className="evaluation-table">
                        <thead>
                          <tr>
                            <th>Method</th>
                            <th>Precision@1</th>
                            <th>Recall@3</th>
                            <th>nDCG@3</th>
                            <th>MRR</th>
                          </tr>
                        </thead>

                        <tbody>
                          {evaluationResults.map(item => (
                            <tr
                              key={item.name}
                              className={
                                item.name === "Hybrid RRF"
                                  ? "best-method"
                                  : ""
                              }
                            >
                              <td className="method-label">{item.name}</td>
                              <td>{item.precision}</td>
                              <td>{item.recall}</td>
                              <td>{item.ndcg}</td>
                              <td>{item.mrr}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>

                      <p className="evaluation-note">
                        Precision@1 measures the relevance of the first result.
                        Recall@3 measures how many relevant sources are retrieved
                        in the top three. nDCG@3 measures ranking quality, and
                        MRR measures the reciprocal rank of the first relevant
                        result.
                      </p>
                    </div>

                    <div className="evaluation-panel">
                      <h3>Average Retrieval Latency</h3>

                      {evaluationResults.map(item => (
                        <div className="latency-row" key={item.name}>
                          <div className="latency-info">
                            <span>{item.name}</span>
                            <strong>{formatLatency(item.average)}</strong>
                          </div>

                          <div className="latency-track">
                            <div
                              className="latency-fill"
                              style={{
                                width: `${
                                  bestAverageLatency > 0
                                    ? Math.max(
                                        (item.average / bestAverageLatency) * 100,
                                        0.5
                                      )
                                    : 0
                                }%`
                              }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>

                    <div className="evaluation-panel">
                      <h3>Latency Details</h3>

                      <table className="evaluation-table">
                        <thead>
                          <tr>
                            <th>Method</th>
                            <th>Average</th>
                            <th>p95 Latency</th>
                          </tr>
                        </thead>

                        <tbody>
                          {evaluationResults.map(item => (
                            <tr key={item.name}>
                              <td className="method-label">{item.name}</td>
                              <td>{formatLatency(item.average)}</td>
                              <td>{formatLatency(item.p95)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>

                      <p className="evaluation-note">
                        p95 latency represents the 95th percentile of measured
                        query latency. Lower values indicate more consistent
                        response times.
                      </p>
                    </div>

                    <div className="evaluation-panel">
                      <h3>Benchmark Conclusion</h3>

                      <span className="evaluation-badge">
                        Recommended baseline: Hybrid RRF
                      </span>

                      <p className="evaluation-note">
                        Hybrid RRF achieved the highest nDCG@3 and MRR
                        in this experiment. It combines semantic retrieval
                        and BM25 keyword retrieval using Reciprocal
                        Rank Fusion.
                      </p>

                      <p className="evaluation-note">
                        BM25 was the fastest method. CrossEncoder reranking
                        did not improve retrieval metrics on this dataset
                        and increased average latency.
                      </p>
                    </div>

                    <div className="evaluation-panel">
                      <h3>Evaluation Methodology</h3>

                      <p className="evaluation-note">
                        • Dataset contains {evaluationMetadata.numberOfQueries}
                        queries and {evaluationMetadata.corpusSize} source documents.
                        <br />
                        • Evaluation uses source-level relevance labels.
                        <br />
                        • BM25 index construction is excluded from query latency.
                        <br />
                        • Semantic and hybrid latency includes Gemini embedding
                        API and Qdrant retrieval.
                        <br />
                        • CrossEncoder model loading may be included in the
                        first measurement.
                        <br />
                        • Measurements were collected sequentially, not under
                        concurrent production load.
                        <br />
                        • Results are specific to this dataset and benchmark
                        environment.
                      </p>

                      {evaluationMetadata.evaluationDate && (
                        <p className="evaluation-note">
                          Last evaluated:{" "}
                          {formatDate(evaluationMetadata.evaluationDate)}
                        </p>
                      )}
                    </div>
                  </>
                )}

            </section>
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
