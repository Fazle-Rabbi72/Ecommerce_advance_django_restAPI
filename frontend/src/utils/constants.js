const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1/";

export const BASE_URL = API_BASE;
// Derive server root from the API base URL when VITE_SERVER_URL is not set explicitly
export const SERVER_URL =
  import.meta.env.VITE_SERVER_URL || API_BASE.replace(/\/api\/v1\/?$/, "/");
