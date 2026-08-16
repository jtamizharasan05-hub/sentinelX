import axios from "axios";

const client = axios.create({
  baseURL: "/api",
  timeout: 20000,
});

export async function lookupIOC(value) {
  const { data } = await client.post("/iocs/lookup", { value });
  return data;
}

export async function getHistory(limit = 25) {
  const { data } = await client.get("/iocs/history", { params: { limit } });
  return data;
}

export async function getSearch(id) {
  const { data } = await client.get(`/iocs/${id}`);
  return data;
}

export async function getDashboardStats() {
  const { data } = await client.get("/dashboard/stats");
  return data;
}

export function reportDownloadUrl(id) {
  return `/api/reports/${id}`;
}

export default client;
