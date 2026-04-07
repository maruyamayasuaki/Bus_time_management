export type SearchType = "current" | "departure" | "arrival";

export interface StopResult {
  id: number;
  stop_name: string;
  normalized_name: string;
  operator_name: string;
  stop_lat: number | null;
  stop_lon: number | null;
}

export interface SearchRequest {
  origin_stop_normalized_name: string;
  destination_stop_normalized_name: string;
  search_type: SearchType;
  time?: string;       // HH:MM
  date?: string;       // YYYY-MM-DD
  limit?: number;
}

export interface TimetableResult {
  operator_name: string;
  route_short_name: string | null;
  route_long_name: string | null;
  trip_headsign: string | null;
  departure_time: string;   // HH:MM
  arrival_time: string | null;
  travel_minutes: number | null;
}
