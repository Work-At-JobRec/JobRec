// Job listings come from the Flask API (app/src/jobs.py documents the job shape).

export async function fetchJobs(accessToken, params = {}) {
  const query = new URLSearchParams();
  if (params.desiredSalary != null) query.set("desired_salary", params.desiredSalary);
  if (params.location) query.set("location", params.location);
  if (params.pageSize != null) query.set("page_size", params.pageSize);
  const suffix = query.size ? `?${query}` : "";
  const res = await fetch(`/api/jobs${suffix}`, {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  if (!res.ok) throw new Error(`Failed to load jobs (${res.status})`);
  return res.json();
}

// Resolves to null when the job doesn't exist.
export async function fetchJob(id, accessToken) {
  const res = await fetch(`/api/jobs/${encodeURIComponent(id)}`, {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`Failed to load job (${res.status})`);
  return res.json();
}

// Reasons a user can pick when reporting a listing. `code` is what gets sent to the
// backend (stable, safe to store in a DB column); `label` is only for display.
export const REPORT_REASONS = [
  { code: "closed", label: "Listing is no longer open." },
  { code: "inaccurate", label: "Listing contains inaccuracies." },
  { code: "harmful", label: "Listing contains harmful content." },
  { code: "compatibility", label: "Listing's compatibility rating is inaccurate." },
  { code: "other", label: "Other:" },
];

// Sends a user's report about a job listing to POST /api/jobs/<job_id>/report (app/jobrec/reports.py).
// Body: { "reason": "<one of REPORT_REASONS codes>", "details": "<free text, or null>" };
// `details` holds the text typed into the "Other" box and is only set when reason is "other".
// The backend stores the report anonymously and hides the job from this user's recommendations.
// 201 = saved, 200 = this user already reported it, 429 = too many reports in the last hour.
export async function reportJob(id, { reason, details }, accessToken) {
  const res = await fetch(`/api/jobs/${encodeURIComponent(id)}/report`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ reason, details: details ?? null }),
  });
  if (res.status === 429) {
    const error = new Error("You've sent a lot of reports in the last hour. Please try again later.");
    error.userMessage = error.message;
    throw error;
  }
  if (!res.ok) throw new Error(`Failed to report job (${res.status})`);
}

// "3 out of 8 skills match", from the job's requirements; null when the job lists no skills.
export function skillsMatchedText(job) {
  const requirements = job.requirements ?? [];
  if (requirements.length === 0) return null;
  const met = requirements.filter((req) => req.met).length;
  return `${met} out of ${requirements.length} skills match`;
}

export function compatibilityColor(score) {
  if (score >= 90) return "text-[#5E9A4E]";
  if (score >= 70) return "text-[#9C9A2E]";
  return "text-[#C0504D]";
}