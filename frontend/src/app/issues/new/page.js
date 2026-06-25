import Link from "next/link";
import { redirect } from "next/navigation";
import { getSession } from "@/lib/session";
import { apiFetch } from "@/lib/api";
import CreateIssueForm from "./CreateIssueForm";

const cancelClass =
  "inline-flex items-center rounded-[3px] border border-[#dfe1e6] bg-white px-3.5 py-2 text-sm font-medium text-[#172b4d] hover:bg-[#f4f5f7] dark:border-[#30363d] dark:bg-[#161b22] dark:text-[#e6edf3] dark:hover:bg-[#21262d]";

export default async function NewIssuePage() {
  const session = await getSession();
  if (!session) redirect("/login");

  const usersRes = await apiFetch("/api/v1/users");
  const users = usersRes.ok ? await usersRes.json() : [];

  return (
    <div className="flex-1 bg-[#f4f5f7] dark:bg-[#0d1117]">
      <div className="mx-auto max-w-[1280px] bg-white shadow-[0_1px_2px_rgba(9,30,66,0.08),0_0_1px_rgba(9,30,66,0.12)] dark:bg-[#161b22] dark:shadow-[0_1px_2px_rgba(0,0,0,0.4)]">
        <div className="flex items-start justify-between px-8 pt-6">
          <div>
            <p className="text-xs text-[#6b778c] dark:text-[#8b949e]">
              <Link
                href="/issues"
                className="text-[#0052cc] no-underline hover:underline dark:text-[#4c9aff]"
              >
                Issues
              </Link>{" "}
              / Create
            </p>
            <h1 className="mt-1 text-2xl font-bold text-[#172b4d] dark:text-[#e6edf3]">
              Create issue
            </h1>
          </div>
          <Link href="/issues" className={cancelClass}>
            Cancel
          </Link>
        </div>
        <CreateIssueForm users={users} />
      </div>
    </div>
  );
}
