const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

export type HealthResponse = { status: string };
export type VideoUploadResponse = { id: number; status: string; original_filename: string };
export type VideoSummary = { video_id: number; summary: string };

export async function healthCheck(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error("Health check failed");
  }
  return response.json() as Promise<HealthResponse>;
}

export async function uploadVideo(file: File, token: string): Promise<VideoUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE}/video/upload`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });
  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || "Upload failed");
  }
  return response.json() as Promise<VideoUploadResponse>;
}

export async function login(email: string, password: string): Promise<string> {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) {
    throw new Error("Login failed");
  }
  const payload = (await response.json()) as { access_token: string };
  return payload.access_token;
}
