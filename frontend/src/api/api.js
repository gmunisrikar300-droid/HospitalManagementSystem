import axios from "axios";

const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
const api = axios.create({ baseURL: BASE });

// Access token lives in memory; the refresh token in sessionStorage (cleared when the tab closes).
let accessToken = null;
export const tokens = {
  set(access, refresh) {
    accessToken = access;
    if (refresh) sessionStorage.setItem("hms_refresh", refresh);
  },
  refresh: () => sessionStorage.getItem("hms_refresh"),
  clear() {
    accessToken = null;
    sessionStorage.removeItem("hms_refresh");
  },
};

api.interceptors.request.use((cfg) => {
  if (accessToken) cfg.headers.Authorization = `Bearer ${accessToken}`;
  return cfg;
});

let refreshing = null;
export function refreshAccess() {
  const refresh = tokens.refresh();
  if (!refresh) return Promise.reject(new Error("No refresh token"));
  if (!refreshing) {
    refreshing = axios
      .post(`${BASE}/auth/refresh/`, { refresh })
      .then((r) => {
        tokens.set(r.data.access, r.data.refresh);
        return r.data.access;
      })
      .finally(() => { refreshing = null; });
  }
  return refreshing;
}

api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const { config, response } = error;
    const isAuthCall = config?.url?.startsWith("/auth/");
    if (response?.status === 401 && !config._retried && !isAuthCall) {
      config._retried = true;
      try {
        await refreshAccess();
        return api(config);
      } catch {
        tokens.clear();
        window.dispatchEvent(new Event("hms:logout"));
      }
    }
    return Promise.reject(error);
  }
);

// Turn a DRF error response into one readable string.
export function errText(e) {
  const d = e?.response?.data;
  if (!d) return e?.message || "Something went wrong.";
  if (typeof d === "string") return d;
  if (d.detail) return d.detail;
  return Object.entries(d)
    .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(" ") : v}`)
    .join(" | ");
}

export const list = (r) => r.data.results ?? r.data;
export default api;
