const BASE_URL = "/api";

async function request(endpoint, options = {}) {
  const res = await fetch(`${BASE_URL}${endpoint}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: "Request failed" }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  search: (query, useAiRanking = true) =>
    request("/search", {
      method: "POST",
      body: JSON.stringify({ query, use_ai_ranking: useAiRanking }),
    }),

  getSolutions: () => request("/solutions"),

  getSolution: (id) => request(`/solutions/${id}`),

  createSolution: (data) =>
    request("/solutions", { method: "POST", body: JSON.stringify(data) }),

  updateSolution: (id, data) =>
    request(`/solutions/${id}`, { method: "PUT", body: JSON.stringify(data) }),

  rateSolution: (id, helpful, feedback = "") =>
    request(`/solutions/${id}/rate`, {
      method: "POST",
      body: JSON.stringify({ helpful, feedback }),
    }),

  extractKeywords: (text) =>
    request("/extract-keywords", { method: "POST", body: JSON.stringify({ text }) }),

  getStats: () => request("/stats"),

  seedData: () => request("/seed", { method: "POST" }),
};
