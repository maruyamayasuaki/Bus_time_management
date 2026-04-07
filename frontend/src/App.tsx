import { useState } from "react";
import { SearchForm } from "./components/SearchForm";
import { TimetableList } from "./components/TimetableList";
import { useTimetableSearch } from "./hooks/useSearch";
import type { SearchType } from "./types";

export default function App() {
  const { search, results, isLoading, error } = useTimetableSearch();
  const [searched, setSearched] = useState(false);

  function handleSearch(params: {
    originName: string;
    destName: string;
    searchType: SearchType;
    time: string;
    date: string;
  }) {
    setSearched(true);
    search({
      origin_stop_normalized_name: params.originName,
      destination_stop_normalized_name: params.destName,
      search_type: params.searchType,
      time: params.time || undefined,
      date: params.date || undefined,
      limit: 30,
    });
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-lg mx-auto px-4 py-6 space-y-4">
        <SearchForm onSearch={handleSearch} isLoading={isLoading} />
        <TimetableList
          results={results}
          isLoading={isLoading}
          error={error}
          searched={searched}
        />
      </div>
    </div>
  );
}
