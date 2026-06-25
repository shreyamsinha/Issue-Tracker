"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { apiFetch } from "@/lib/api";

function parseApiMessage(data) {
  return (
    data?.error?.message ||
    (Array.isArray(data?.detail) ? data.detail[0]?.msg : data?.detail) ||
    null
  );
}

export async function createIssueAction(_prevState, formData) {
  const title = formData.get("title")?.trim();
  const description = formData.get("description")?.trim() || null;
  const priority = formData.get("priority") || "medium";
  const assigneeRaw = formData.get("assignee_id")?.trim();
  const reviewerRaw = formData.get("reviewer_id")?.trim();

  if (!title) {
    return { errors: { title: ["Title is required."] } };
  }

  const body = {
    title,
    ...(description ? { description } : {}),
    priority,
    ...(assigneeRaw ? { assignee_id: Number(assigneeRaw) } : {}),
    ...(reviewerRaw ? { reviewer_id: Number(reviewerRaw) } : {}),
  };

  let res;
  try {
    res = await apiFetch("/api/v1/issues", {
      method: "POST",
      body: JSON.stringify(body),
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    const message =
      parseApiMessage(data) || "Failed to create issue. Please try again.";
    return { message };
  }

  const issue = await res.json();
  redirect(`/issues/${issue.id}`);
}

export async function updateIssueAction(issueId, _prevState, formData) {
  const title = formData.get("title")?.trim();
  if (!title) {
    return { errors: { title: ["Title is required."] } };
  }

  const descriptionRaw = formData.get("description");
  const description =
    descriptionRaw == null || String(descriptionRaw).trim() === ""
      ? null
      : String(descriptionRaw).trim();

  const priority = formData.get("priority") || "medium";
  const assigneeRaw = formData.get("assignee_id");
  const reviewerRaw = formData.get("reviewer_id");

  const body = {
    title,
    description,
    priority,
    assignee_id:
      assigneeRaw === "" || assigneeRaw == null ? null : Number(assigneeRaw),
    reviewer_id:
      reviewerRaw === "" || reviewerRaw == null ? null : Number(reviewerRaw),
  };

  let res;
  try {
    res = await apiFetch(`/api/v1/issues/${issueId}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    return {
      message:
        parseApiMessage(data) || "Failed to update issue. Please try again.",
    };
  }

  revalidatePath(`/issues/${issueId}`);
  return { success: true };
}

export async function transitionIssueStatusAction(issueId, newStatus) {
  let res;
  try {
    res = await apiFetch(`/api/v1/issues/${issueId}`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    return {
      message:
        parseApiMessage(data) || "Failed to change status. Please try again.",
    };
  }

  revalidatePath(`/issues/${issueId}`);
  return { success: true };
}

export async function deleteIssueAction(issueId) {
  let res;
  try {
    res = await apiFetch(`/api/v1/issues/${issueId}`, {
      method: "DELETE",
    });
  } catch {
    return { message: "Network error. Please try again." };
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    return {
      message:
        parseApiMessage(data) || "Failed to delete issue. Please try again.",
    };
  }

  revalidatePath("/issues");
  redirect("/issues");
}
