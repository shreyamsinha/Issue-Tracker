import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-1 flex-col items-center justify-center bg-[#f4f5f7] px-4 dark:bg-[#0d1117]">
      <main className="flex flex-col items-center gap-8 text-center">
        <div className="flex flex-col items-center gap-3">
          <h1 className="text-4xl font-semibold tracking-tight text-[#172b4d] dark:text-[#e6edf3]">
            Issue Tracker
          </h1>
          <p className="max-w-sm text-lg text-[#6b778c] dark:text-[#8b949e]">
            Track, manage, and resolve issues with your team.
          </p>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          <Link
            href="/login"
            className="inline-flex h-11 min-w-[140px] items-center justify-center rounded-[3px] border border-[#0052cc] bg-[#0052cc] px-8 text-sm font-medium text-white transition-colors hover:bg-[#0747a6] dark:border-[#4c9aff] dark:bg-[#4c9aff] dark:hover:bg-[#2684ff]"
          >
            Sign in
          </Link>
          <Link
            href="/register"
            className="inline-flex h-11 min-w-[140px] items-center justify-center rounded-[3px] border border-[#dfe1e6] bg-white px-8 text-sm font-medium text-[#172b4d] transition-colors hover:bg-[#f4f5f7] dark:border-[#30363d] dark:bg-[#161b22] dark:text-[#e6edf3] dark:hover:bg-[#21262d]"
          >
            Create account
          </Link>
        </div>
      </main>
    </div>
  );
}
