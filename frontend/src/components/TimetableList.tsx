import type { TimetableResult } from "../types";
import { BusResultCard } from "./BusResultCard";

interface Props {
  results: TimetableResult[];
  isLoading: boolean;
  error: string | null;
  searched: boolean;
}

export function TimetableList({ results, isLoading, error, searched }: Props) {
  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-600" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
        {error}
      </div>
    );
  }

  if (!searched) {
    return (
      <div className="text-center text-gray-400 py-12">
        <p>停留所を選択して検索してください</p>
      </div>
    );
  }

  if (results.length === 0) {
    return (
      <div className="text-center text-gray-500 py-12">
        <p>該当するバスが見つかりませんでした</p>
        <p className="text-sm mt-1">検索条件を変更してみてください</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-gray-500">{results.length}件の結果</p>
      {results.map((r, i) => (
        <BusResultCard key={`${r.operator_name}-${r.departure_time}-${i}`} result={r} />
      ))}
    </div>
  );
}
