"use client";

import { useActionState } from "react";
import Link from "next/link";
import { registerAction } from "@/app/actions/auth";
import AuthSplitLayout from "@/components/auth/AuthSplitLayout";
import AuthInputField from "@/components/auth/AuthInputField";
import AuthStatusMessage from "@/components/auth/AuthStatusMessage";
import { AUTH_CONFIG } from "@/components/auth/authConfig";

const cfg = AUTH_CONFIG.register;

export default function RegisterPage() {
  const [state, formAction, isPending] = useActionState(registerAction, null);

  return (
    <AuthSplitLayout
      sideTitle={cfg.sideTitle
        .split("\n")
        .reduce(
          (acc, line, i) => (i === 0 ? [line] : [...acc, <br key={i} />, line]),
          [],
        )}
      sideDescription={cfg.sideDescription}
    >
      <div className="w-full">
        <h2 className="text-[22px] font-semibold tracking-tight text-[#172b4d] dark:text-[#e6edf3]">
          {cfg.heading}
        </h2>
        <p className="mt-2 mb-6 text-sm text-[#6b778c] dark:text-[#8b949e]">
          {cfg.subheading}
        </p>

        <form action={formAction} className="flex flex-col gap-4" noValidate>
          <AuthInputField
            id="email"
            name="email"
            label="Email"
            type="email"
            autoComplete="email"
            required
            placeholder="you@example.com"
            error={state?.errors?.email?.[0]}
          />

          <AuthInputField
            id="username"
            name="username"
            label="Username"
            type="text"
            autoComplete="username"
            required
            placeholder="jane_doe"
            minLength={3}
            maxLength={32}
            pattern="^[a-zA-Z0-9_-]+$"
            help="3–32 chars · letters, numbers, _ or -"
            error={state?.errors?.username?.[0]}
          />

          <AuthInputField
            id="password"
            name="password"
            label="Password"
            type="password"
            autoComplete="new-password"
            required
            placeholder="At least 8 characters"
            minLength={8}
            maxLength={128}
            error={state?.errors?.password?.[0]}
          />

          <AuthStatusMessage message={state?.message} />

          <button
            type="submit"
            disabled={isPending}
            className="w-full inline-flex items-center justify-center rounded-[3px] border border-[#0052cc] bg-[#0052cc] py-2.5 text-sm font-medium text-white transition-colors hover:bg-[#0747a6] disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isPending ? cfg.pendingLabel : cfg.submitLabel}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-[#6b778c] dark:text-[#8b949e]">
          {cfg.switchText}{" "}
          <Link
            href={cfg.switchHref}
            className="font-medium text-[#0052cc] hover:underline dark:text-[#4c9aff]"
          >
            {cfg.switchLinkText}
          </Link>
        </p>
      </div>
    </AuthSplitLayout>
  );
}
