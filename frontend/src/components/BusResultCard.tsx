import type { TimetableResult } from "../types";

interface Props {
  result: TimetableResult;
}

export function BusResultCard({ result }: Props) {
  const routeLabel = result.route_short_name ?? result.route_long_name ?? "";

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-medium text-white bg-primary-600 px-2 py-0.5 rounded">
              {result.operator_name}
            </span>
            {routeLabel && (
              <span className="text-sm font-semibold text-gray-700">{routeLabel}系統</span>
            )}
            {result.trip_headsign && (
              <span className="text-sm text-gray-500">({result.trip_headsign}行き)</span>
            )}
          </div>
          <div className="flex items-center gap-3 mt-2">
            <div className="text-center">
              <p className="text-xs text-gray-400">出発</p>
              <p className="text-2xl font-bold text-gray-900">{result.departure_time}</p>
            </div>
            <div className="flex-1 flex items-center gap-1">
              <div className="h-px flex-1 bg-gray-300" />
              {result.travel_minutes != null && (
                <span className="text-xs text-gray-400 whitespace-nowrap">
                  {result.travel_minutes}分
                </span>
              )}
              <div className="h-px flex-1 bg-gray-300" />
            </div>
            {result.arrival_time && (
              <div className="text-center">
                <p className="text-xs text-gray-400">到着</p>
                <p className="text-2xl font-bold text-gray-900">{result.arrival_time}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
