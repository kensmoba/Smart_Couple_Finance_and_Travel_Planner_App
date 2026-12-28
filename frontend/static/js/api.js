/**
 * Shared API client helper.
 * Centralizes fetch calls so migrating to Next.js or an external API host later is trivial.
 */
const API_BASE = "";

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    let message = `HTTP ${response.status}`;
    try {
      const err = await response.json();
      message = err.detail || message;
    } catch (_) {
      // Ignore non-JSON error body
    }
    throw new Error(message);
  }
  if (response.status === 204) {
    return null;
  }
  return response.json();
}

function formatIDR(amount) {
  return `Rp ${Number(amount || 0).toLocaleString("id-ID")}`;
}
