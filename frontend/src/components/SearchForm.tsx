import { useState, useRef, useEffect } from "react";
import { useStopSearch } from "../hooks/useSearch";
import type { SearchType, StopResult } from "../types";

interface Props {
  onSearch: (params: {
    originName: string;
    destName: string;
    searchType: SearchType;
    time: string;
    date: string;
  }) => void;
  isLoading: boolean;
}

interface StopInputProps {
  label: string;
  value: string;
  onSelect: (stop: StopResult) => void;
  placeholder: string;
}

function StopInput({ label, value, onSelect, placeholder }: StopInputProps) {
  const [query, setQuery] = useState(value);
  const [open, setOpen] = useState(false);
  const { data: stops } = useStopSearch(query);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setQuery(value);
  }, [value]);

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (!containerRef.current?.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  // 重複を除いた停留所リスト（normalized_nameで代表1件）
  const uniqueStops = stops
    ? Object.values(
        stops.reduce<Record<string, StopResult>>((acc, s) => {
          if (!acc[s.normalized_name]) acc[s.normalized_name] = s;
          return acc;
        }, {})
      )
    : [];

  return (
    <div ref={containerRef} className="relative">
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <input
        type="text"
        className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
        placeholder={placeholder}
        value={query}
        onChange={(e) => {
          setQuery(e.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
      />
      {open && uniqueStops.length > 0 && (
        <ul className="absolute z-10 w-full bg-white border border-gray-200 rounded-lg shadow-lg mt-1 max-h-48 overflow-y-auto">
          {uniqueStops.map((s) => (
            <li
              key={s.normalized_name}
              className="px-3 py-2 hover:bg-gray-100 cursor-pointer text-sm"
              onMouseDown={() => {
                onSelect(s);
                setQuery(s.stop_name);
                setOpen(false);
              }}
            >
              {s.stop_name}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function SearchForm({ onSearch, isLoading }: Props) {
  const [origin, setOrigin] = useState<StopResult | null>(null);
  const [dest, setDest] = useState<StopResult | null>(null);
  const [searchType, setSearchType] = useState<SearchType>("current");
  const [time, setTime] = useState("");
  const today = new Date().toISOString().split("T")[0];
  const [date, setDate] = useState(today);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!origin || !dest) return;
    onSearch({
      originName: origin.normalized_name,
      destName: dest.normalized_name,
      searchType,
      time,
      date,
    });
  }

  function swapStops() {
    setOrigin(dest);
    setDest(origin);
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow p-5 space-y-4">
      <h1 className="text-xl font-bold text-gray-800">京都バス横断検索</h1>
      <p className="text-xs text-gray-500">
        複数のバス会社の時刻表を一括検索します
      </p>

      {/* 停留所選択 */}
      <div className="space-y-2">
        <StopInput
          label="出発停留所"
          value={origin?.stop_name ?? ""}
          onSelect={setOrigin}
          placeholder="例: 樫原鴫谷"
        />
        <div className="flex justify-center">
          <button
            type="button"
            onClick={swapStops}
            className="text-primary-600 text-sm hover:underline"
          >
            ↑↓ 入れ替え
          </button>
        </div>
        <StopInput
          label="到着停留所"
          value={dest?.stop_name ?? ""}
          onSelect={setDest}
          placeholder="例: 桂御陵坂"
        />
      </div>

      {/* 検索タイプ */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">検索条件</label>
        <div className="flex gap-2 flex-wrap">
          {(["current", "departure", "arrival"] as SearchType[]).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setSearchType(t)}
              className={`px-3 py-1.5 rounded-full text-sm border transition-colors ${
                searchType === t
                  ? "bg-primary-600 text-white border-primary-600"
                  : "border-gray-300 text-gray-600 hover:border-primary-400"
              }`}
            >
              {t === "current" && "現在時刻以降"}
              {t === "departure" && "出発時刻指定"}
              {t === "arrival" && "到着時刻指定"}
            </button>
          ))}
        </div>
      </div>

      {/* 時刻・日付 */}
      {searchType !== "current" && (
        <div className="flex gap-3">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {searchType === "departure" ? "出発時刻" : "到着時刻"}
            </label>
            <input
              type="time"
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
              value={time}
              onChange={(e) => setTime(e.target.value)}
              required={searchType !== "current"}
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-1">日付</label>
            <input
              type="date"
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
              value={date}
              onChange={(e) => setDate(e.target.value)}
            />
          </div>
        </div>
      )}

      <button
        type="submit"
        disabled={!origin || !dest || isLoading}
        className="w-full bg-primary-600 hover:bg-primary-700 disabled:bg-gray-300 text-white font-medium py-2.5 rounded-lg transition-colors"
      >
        {isLoading ? "検索中..." : "検索"}
      </button>
    </form>
  );
}
