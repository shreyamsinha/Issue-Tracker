"use client";

import { useActionState } from "react";
import Link from "next/link";
import { createIssueAction } from "@/app/actions/issues";

const fieldLabel =
  "mb-1 block text-xs font-semibold uppercase tracking-wide text-[#6b778c] dark:text-[#8b949e]";
const inputClass =
  "w-full rounded-[3px] border border-[#dfe1e6] bg-[#fafbfc] px-2.5 py-2 text-sm text-[#172b4d] outline-none focus:border-[#0052cc] focus:bg-white focus:shadow-[0_0_0_2px_#deebff] dark:border-[#30363d] dark:bg-[#0d1117] dark:text-[#e6edf3] dark:focus:border-[#4c9aff] dark:focus:bg-[#161b22] dark:focus:shadow-[0_0_0_2px_#1c2a4a]";
const btnSecondary =
  "inline-flex items-center justify-center rounded-[3px] border border-[#dfe1e6] bg-white px-3.5 py-2 text-sm font-medium text-[#172b4d] hover:bg-[#f4f5f7] dark:border-[#30363d] dark:bg-[#161b22] dark:text-[#e6edf3] dark:hover:bg-[#21262d]";

export default function CreateIssueForm({ users = [] }) {
  const [state, formAction, isPending] = useActionState(
    createIssueAction,
    null,
  );

  return (
    <form action={formAction}>
      <div className="grid grid-cols-1 gap-6 px-8 pb-8 pt-2 lg:grid-cols-[1fr_320px]">
        <div className="min-w-0">
          <h3 className="mb-4 text-[13px] font-bold uppercase tracking-[0.5px] text-[#6b778c] dark:text-[#8b949e]">
            Issue details
          </h3>

          <div className="mb-4">
            <label htmlFor="title" className={fieldLabel}>
              Title *
            </label>
            <input
              id="title"
              name="title"
              type="text"
              required
              maxLength={255}
              placeholder="Short summary of the issue"
              className={inputClass}
            />
            <p className="mt-1 text-xs text-[#6b778c] dark:text-[#8b949e]">
              1–255 characters
            </p>
            {state?.errors?.title?.[0] && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">
                {state.errors.title[0]}
              </p>
            )}
          </div>

          <div className="mb-4">
            <label htmlFor="description" className={fieldLabel}>
              Description
            </label>
            <textarea
              id="description"
              name="description"
              rows={10}
              placeholder="Add context, steps to reproduce, expected vs. actual behavior..."
              className={`${inputClass} min-h-[220px] resize-y`}
            />
            <p className="mt-1 text-xs text-[#6b778c] dark:text-[#8b949e]">
              Markdown supported
            </p>
          </div>

          {state?.message && (
            <p className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">
              {state.message}
            </p>
          )}

          <div className="mt-6 flex justify-end gap-2 border-t border-[#dfe1e6] pt-4 dark:border-[#30363d]">
            <Link href="/issues" className={btnSecondary}>
              Cancel
            </Link>
            <button
              type="submit"
              disabled={isPending}
              className="inline-flex items-center justify-center rounded-[3px] border border-[#0052cc] bg-[#0052cc] px-3.5 py-2 text-sm font-medium text-white hover:bg-[#0747a6] disabled:opacity-50 dark:border-[#4c9aff] dark:bg-[#4c9aff] dark:hover:bg-[#2684ff]"
            >
              {isPending ? "Creating…" : "Create issue"}
            </button>
          </div>
        </div>

        <aside className="h-fit rounded border border-[#dfe1e6] bg-[#fafbfc] p-4 lg:self-start dark:border-[#30363d] dark:bg-[#21262d]">
          <h3 className="mb-4 text-[13px] font-bold uppercase tracking-[0.5px] text-[#6b778c] dark:text-[#8b949e]">
            Properties
          </h3>

          <div className="mb-4">
            <label htmlFor="status_readonly" className={fieldLabel}>
              Status
            </label>
            <select
              id="status_readonly"
              disabled
              className={`${inputClass} cursor-not-allowed opacity-80`}
              defaultValue="open"
            >
              <option value="open">Open (default on create)</option>
            </select>
          </div>

          <div className="mb-4">
            <label htmlFor="priority" className={fieldLabel}>
              Priority
            </label>
            <select
              id="priority"
              name="priority"
              defaultValue="medium"
              className={inputClass}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>

          <div className="mb-4">
            <label htmlFor="assignee_id" className={fieldLabel}>
              Assignee
            </label>
            <select
              id="assignee_id"
              name="assignee_id"
              defaultValue=""
              className={inputClass}
            >
              <option value="">— Unassigned —</option>
              {users.map((u) => (
                <option key={u.id} value={u.id}>
                  {u.username}
                </option>
              ))}
            </select>
          </div>

          <div className="mb-0">
            <label htmlFor="reviewer_id" className={fieldLabel}>
              Reviewer
            </label>
            <select
              id="reviewer_id"
              name="reviewer_id"
              defaultValue=""
              className={inputClass}
            >
              <option value="">— Unassigned —</option>
              {users.map((u) => (
                <option key={`rev-${u.id}`} value={u.id}>
                  {u.username}
                </option>
              ))}
            </select>
          </div>
        </aside>
      </div>
    </form>
  );
}
