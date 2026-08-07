// fetch wrapper that attaches the JWT and throws on non-2xx.
const TOKEN_KEY = "linksnip_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  let payload;
  if (form) {
    headers["Content-Type"] = "application/x-www-form-urlencoded";
    payload = new URLSearchParams(form).toString();
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const res = await fetch(path, { method, headers, body: payload });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
}

// Auth
export const signup = (email, password) => request("/auth/signup", { method: "POST", body: { email, password } });
export const login = (email, password) => request("/auth/login", { method: "POST", form: { username: email, password } });

// Links
export const shorten = (url, custom_alias) =>
  request("/api/shorten", { method: "POST", body: custom_alias ? { url, custom_alias } : { url } });
export const listLinks = () => request("/api/links");
export const linkStats = (code) => request(`/api/links/${code}/stats`);
export const deleteLink = (code) => request(`/api/links/${code}`, { method: "DELETE" });
