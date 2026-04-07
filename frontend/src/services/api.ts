import axios from "axios";
import type { SearchRequest, TimetableResult, StopResult } from "../types";

const client = axios.create({
  baseURL: "/api/v1",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

export async function searchTimetable(req: SearchRequest): Promise<TimetableResult[]> {
  const { data } = await client.post<TimetableResult[]>("/search/timetable", req);
  return data;
}

export async function searchStops(query: string): Promise<StopResult[]> {
  if (!query.trim()) return [];
  const { data } = await client.get<StopResult[]>("/stops/search", {
    params: { query },
  });
  return data;
}
