/**
 * /runs page — full paginated run list.
 */

import { api } from "@/lib/api";
import { RunsTable } from "@/components/RunsTable";

export default async function RunsPage({
  searchParams,
}: {
  searchParams: { agent_name?: string; status?: string; page?: string };
}) {
  const page = parseInt(searchParams.page ?? "1", 10);

  let data = null;
  let error = null;
  try {
    data = await api.getRuns({
      agent_name: searchParams.agent_name,
      status: searchParams.status,
      page,
      page_size: 50,
    });
  } catch (err) {
    error = String(err);
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold text-white">All Runs</h1>
        {data && (
          <p className="text-gray-500 text-sm mt-1">
            {data.total.toLocaleString()} total runs
          </p>
        )}
      </div>

      {error && (
        <div className="bg-red-900/20 border border-red-800 text-red-400 rounded-lg p-4 text-sm">
          {error}
        </div>
      )}

      {data && <RunsTable runs={data.items} />}

      {/* Pagination */}
      {data && data.total > 50 && (
        <div className="flex gap-2 justify-center text-sm">
          {page > 1 && (
            <a
              href={`/runs?page=${page - 1}`}
              className="px-4 py-2 bg-gray-800 rounded hover:bg-gray-700 transition-colors"
            >
              ← Previous
            </a>
          )}
          <span className="px-4 py-2 text-gray-500">
            Page {page} of {Math.ceil(data.total / 50)}
          </span>
          {page * 50 < data.total && (
            <a
              href={`/runs?page=${page + 1}`}
              className="px-4 py-2 bg-gray-800 rounded hover:bg-gray-700 transition-colors"
            >
              Next →
            </a>
          )}
        </div>
      )}
    </div>
  );
}
