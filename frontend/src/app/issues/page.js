import { redirect } from "next/navigation";
import { Suspense } from "react";
import Link from "next/link";
import { getSession } from "@/lib/session";
import { apiFetch } from "@/lib/api";
import IssueFilters from "@/components/issues/IssueFilters";
import IssueTabs from "@/components/issues/IssueTabs";
import IssueTable from "@/components/issues/IssueTable";
import Pagination from "@/components/issues/Pagination";

const LIMIT = 20;

export const metadata = {
  title: "Issues — Issue Tracker",
};

export default async function IssuesPage({ searchParams }) {
  const session = await getSession();
  if (!session) redirect("/login");

  const params = await searchParams;
  const tab = params?.tab ?? "open";
  const q = params?.q ?? "";
  const priority = params?.priority ?? "";
  const page = Math.max(1, parseInt(params?.page ?? "1", 10));
  const offset = (page - 1) * LIMIT;
  const isClosedTab = tab === "closed";

  // Build query for the current page data
  const query = new URLSearchParams();
  if (isClosedTab) query.set("status", "closed");
  if (q) query.set("q", q);
  if (priority) query.set("priority", priority);
  query.set("limit", String(LIMIT));
  query.set("offset", String(offset));

  // Parallel fetches: page data + tab counts (async-parallel best practice)
  const [pageRes, closedCountRes, allCountRes] = await Promise.all([
    apiFetch(`/api/v1/issues?${query}`),
    apiFetch("/api/v1/issues?status=closed&limit=1"),
    apiFetch("/api/v1/issues?limit=1"),
  ]);

  if (!pageRes.ok) {
    return (
      <div className="flex flex-1 items-center justify-center bg-[#f4f5f7] dark:bg-zinc-950">
        <p className="text-sm text-[#6b778c]">
          Failed to load issues. Please try again.
        </p>
      </div>
    );
  }

  const [pageData, closedData, allData] = await Promise.all([
    pageRes.json(),
    closedCountRes.ok ? closedCountRes.json() : { total: 0 },
    allCountRes.ok ? allCountRes.json() : { total: 0 },
  ]);

  const closedCount = closedData.total;
  const openCount = allData.total - closedData.total;

  // For the open tab, filter out closed issues from the response
  const issues = isClosedTab
    ? pageData.items
    : pageData.items.filter((item) => item.status !== "closed");

  const displayTotal = isClosedTab ? pageData.total : openCount;

  // Key to reset uncontrolled filter inputs when search params change
  const filterKey = [q, priority].join("|");

  return (
    <div className="flex-1 bg-[#f4f5f7] dark:bg-zinc-950">
      <div className="mx-auto max-w-[1280px] bg-white shadow-[0_1px_2px_rgba(9,30,66,0.08),0_0_1px_rgba(9,30,66,0.12)] dark:bg-zinc-900">
        {/* ── Header ── */}
        <div className="flex items-start justify-between px-8 pt-6">
          <div>
            <p className="text-xs text-[#6b778c] dark:text-zinc-400">
              Projects / Issues
            </p>
            <h1 className="mt-1 text-2xl font-bold text-[#172b4d] dark:text-zinc-50">
              All Issues
            </h1>
          </div>
          <Link
            href="/issues/new"
            className="inline-flex items-center gap-1.5 rounded-[3px] border border-[#0052cc] bg-[#0052cc] px-3.5 py-2 text-sm font-medium text-white transition-colors hover:bg-[#0747a6]"
          >
            + Create issue
          </Link>
        </div>

        {/* ── Filters ── */}
        <Suspense fallback={null}>
          <IssueFilters key={filterKey} />
        </Suspense>

        {/* ── Tabs ── */}
        <Suspense fallback={null}>
          <IssueTabs openCount={openCount} closedCount={closedCount} />
        </Suspense>

        {/* ── Table ── */}
        <IssueTable issues={issues} />

        {/* ── Pagination ── */}
        <Suspense fallback={null}>
          <Pagination total={displayTotal} limit={LIMIT} offset={offset} />
        </Suspense>
      </div>
    </div>
  );
}
