"use server";

import { redirect } from "next/navigation";
import {
  setSession,
  setRefreshToken,
  getSession,
  getRefreshToken,
  clearSession,
} from "@/lib/session";

const BASE_URL = process.env.API_URL ?? "http://localhost:8000";

export async function loginAction(_prevState, formData) {
  const email = formData.get("email");
  const password = formData.get("password");

  if (!email || !email.includes("@")) {
    return { errors: { email: ["Please enter a valid email."] } };
  }
  if (!password || password.length < 8) {
    return {
      errors: { password: ["Password must be at least 8 characters."] },
    };
  }

  let res;
  try {
    res = await fetch(`${BASE_URL}/api/v1/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
      cache: "no-store",
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    const message =
      data?.error?.message ||
      (Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail) ||
      "Invalid email or password.";
    return { message };
  }

  const { access_token } = await res.json();

  // Extract and store the refresh_token the backend set in Set-Cookie
  const rawCookie = res.headers.get("set-cookie") ?? "";
  const match = rawCookie.match(/refresh_token=([^;]+)/);
  if (match) {
    await setRefreshToken(match[1]);
  }

  // Fetch username from /users/me to display in NavBar
  let username = null;
  try {
    const meRes = await fetch(`${BASE_URL}/api/v1/users/me`, {
      headers: { Authorization: `Bearer ${access_token}` },
      cache: "no-store",
    });
    if (meRes.ok) {
      const user = await meRes.json();
      username = user.username;
    }
  } catch {
    // non-fatal — username stays null
  }

  await setSession(access_token, username);
  redirect("/issues");
}

export async function registerAction(_prevState, formData) {
  const username = formData.get("username");
  const email = formData.get("email");
  const password = formData.get("password");

  if (!username || username.trim().length < 3) {
    return {
      errors: { username: ["Username must be at least 3 characters."] },
    };
  }
  if (!email || !email.includes("@")) {
    return { errors: { email: ["Please enter a valid email."] } };
  }
  if (!password || password.length < 8) {
    return {
      errors: { password: ["Password must be at least 8 characters."] },
    };
  }

  let res;
  try {
    res = await fetch(`${BASE_URL}/api/v1/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, email, password }),
      cache: "no-store",
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    const message =
      data?.error?.message ||
      (Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail) ||
      "Registration failed. Please try again.";
    return { message };
  }

  redirect("/login");
}

export async function logoutAction() {
  const session = await getSession();
  const refreshToken = await getRefreshToken();

  // Best-effort: tell the backend to revoke the refresh token
  if (session?.accessToken) {
    try {
      await fetch(`${BASE_URL}/api/v1/auth/logout`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${session.accessToken}`,
          ...(refreshToken ? { Cookie: `refresh_token=${refreshToken}` } : {}),
        },
        cache: "no-store",
      });
    } catch {
      // Ignore — still clear the local session below
    }
  }

  await clearSession();
  redirect("/login");
}
