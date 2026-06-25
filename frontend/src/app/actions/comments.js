"use server";

import { revalidatePath } from "next/cache";
import { apiFetch } from "@/lib/api";

function parseApiMessage(data) {
  return (
    data?.error?.message ||
    (Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail) ||
    null
  );
}

export async function addCommentAction(issueId, _prevState, formData) {
  const content = formData.get("content")?.trim();
  if (!content) {
    return { message: "Comment cannot be empty." };
  }

  let res;
  try {
    res = await apiFetch(`/api/v1/issues/${issueId}/comments`, {
      method: "POST",
      body: JSON.stringify({ content }),
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    return {
      message:
        parseApiMessage(data) || "Failed to add comment. Please try again.",
    };
  }

  revalidatePath(`/issues/${issueId}`);
  return { success: true };
}

export async function deleteCommentAction(issueId, commentId) {
  let res;
  try {
    res = await apiFetch(`/api/v1/comments/${commentId}`, {
      method: "DELETE",
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    return {
      message:
        parseApiMessage(data) || "Failed to delete comment. Please try again.",
    };
  }

  revalidatePath(`/issues/${issueId}`);
  return { success: true };
}
