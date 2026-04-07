import { useState, useCallback } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { searchStops, searchTimetable } from "../services/api";
import type { SearchRequest, TimetableResult } from "../types";

export function useStopSearch(query: string) {
  return useQuery({
    queryKey: ["stops", query],
    queryFn: () => searchStops(query),
    enabled: query.length >= 1,
    staleTime: 60_000,
  });
}

export function useTimetableSearch() {
  const [results, setResults] = useState<TimetableResult[]>([]);
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: (req: SearchRequest) => searchTimetable(req),
    onSuccess: (data) => {
      setResults(data);
      setError(null);
    },
    onError: () => {
      setError("検索中にエラーが発生しました。しばらく時間をおいて再試行してください。");
    },
  });

  const search = useCallback(
    (req: SearchRequest) => mutation.mutate(req),
    [mutation]
  );

  return {
    search,
    results,
    isLoading: mutation.isPending,
    error,
  };
}
