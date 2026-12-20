
import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import {
  render,
  screen,
  fireEvent,
  waitFor,
  cleanup
} from "@testing-library/react";
import App from "./App";

const evaluationData = {
  number_of_queries: 60,
  corpus_size: 14,
  evaluation_date: "2026-12-21T01:41:54",
  results: {
    semantic_search: {
      metrics: {
        Precision: { "1": 0.8 },
        Recall: { "3": 0.9 },
        nDCG: { "3": 0.85 },
        MRR: 0.9
      },
      latency: { average_seconds: 1.06, p95_seconds: 1.5 }
    },
    bm25_search: {
      metrics: {
        Precision: { "1": 0.7 },
        Recall: { "3": 0.8 },
        nDCG: { "3": 0.75 },
        MRR: 0.8
      },
      latency: { average_seconds: 0.001, p95_seconds: 0.002 }
    },
    hybrid_search: {
      metrics: {
        Precision: { "1": 0.93 },
        Recall: { "3": 0.98 },
        nDCG: { "3": 0.985 },
        MRR: 0.9833
      },
      latency: { average_seconds: 0.99, p95_seconds: 1.2 }
    },
    hybrid_search_with_reranking: {
      metrics: {
        Precision: { "1": 0.8 },
        Recall: { "3": 0.85 },
        nDCG: { "3": 0.8 },
        MRR: 0.85
      },
      latency: { average_seconds: 1.32, p95_seconds: 1.8 }
    }
  }
};

describe("Hybrid RAG Dashboard", () => {
  beforeEach(() => {
    localStorage.clear();

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => evaluationData
      })
    );
  });

  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("renders the dashboard correctly", async () => {
    render(<App />);

    expect(screen.getByText("Hybrid")).toBeInTheDocument();
    expect(screen.getByText("Intelligent Search")).toBeInTheDocument();

    expect(
      screen.getByPlaceholderText(/Ask anything about Python/)
    ).toBeInTheDocument();

    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith(
        expect.stringContaining("/api/evaluation")
      );
    });
  });

  it("loads evaluation data successfully", async () => {
    const { container } = render(<App />);

    fireEvent.click(
      screen.getByRole("button", { name: /Analytics/ })
    );

    await waitFor(() => {
      const methodCells = Array.from(
        container.querySelectorAll("td.method-label")
      );

      expect(
        methodCells.some(
          (cell) => cell.textContent.trim() === "Hybrid RRF"
        )
      ).toBe(true);
    });

    expect(
      screen.getByText("Evaluation Queries")
        .parentElement.querySelector("h3")
    ).toHaveTextContent("60");

    expect(
      screen.getByText("Source Documents")
        .parentElement.querySelector("h3")
    ).toHaveTextContent("14");
  });

  it("fills the search input when a suggestion is clicked", () => {
    render(<App />);

    const input = screen.getByPlaceholderText(
      /Ask anything about Python/
    );

    fireEvent.click(
      screen.getByRole("button", {
        name: "How does FastAPI work?"
      })
    );

    expect(input).toHaveValue("How does FastAPI work?");
  });

  it("displays the AI answer and retrieved sources", async () => {
    fetch.mockImplementation(async (url) => {
      if (url.includes("/api/evaluation")) {
        return {
          ok: true,
          json: async () => evaluationData
        };
      }

      return {
        ok: true,
        json: async () => ({
          answer: "FastAPI is a modern Python web framework.",
          sources: [
            {
              source_id: 1,
              filename: "fastapi_backend.md",
              chunk_index: 0
            }
          ]
        })
      };
    });

    render(<App />);

    fireEvent.change(
      screen.getByPlaceholderText(/Ask anything about Python/),
      {
        target: { value: "What is FastAPI?" }
      }
    );

    fireEvent.click(
      document.querySelector(".search-box button")
    );

    expect(
      await screen.findByText(
        "FastAPI is a modern Python web framework."
      )
    ).toBeInTheDocument();

    expect(
      screen.getByText("fastapi_backend.md")
    ).toBeInTheDocument();
  });

  it("displays an error when search fails", async () => {
    fetch.mockImplementation(async (url) => {
      if (url.includes("/api/evaluation")) {
        return {
          ok: true,
          json: async () => evaluationData
        };
      }

      return {
        ok: false,
        json: async () => ({
          detail: "Search service unavailable"
        })
      };
    });

    render(<App />);

    fireEvent.change(
      screen.getByPlaceholderText(/Ask anything about Python/),
      {
        target: { value: "Test query" }
      }
    );

    fireEvent.click(
      document.querySelector(".search-box button")
    );

    expect(
      await screen.findByText("Search service unavailable")
    ).toBeInTheDocument();
  });
});
