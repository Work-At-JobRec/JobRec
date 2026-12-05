// The signed-in user's saved profile location ("City, ST"), or "" when there is none.
export async function fetchProfileLocation(accessToken) {
  const res = await fetch("/api/profile", {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  if (!res.ok) throw new Error(`Failed to load profile (${res.status})`);
  const data = await res.json();
  return data.user_info?.location?.trim() ?? "";
}
