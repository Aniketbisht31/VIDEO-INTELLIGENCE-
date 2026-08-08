import { useEffect, useMemo, useState } from "react";
import { healthCheck, login, uploadVideo, type VideoUploadResponse } from "./lib/api";

type Metric = {
  label: string;
  value: string;
  hint: string;
};

const metrics: Metric[] = [
  { label: "Pipeline stages", value: "12", hint: "Upload, frames, OCR, VLM, embeddings, search" },
  { label: "Model families", value: "6", hint: "YOLOv11, Qwen2.5-VL, CLIP, Whisper, VideoMAE, FAISS" },
  { label: "API endpoints", value: "9", hint: "REST surface for product and research workflows" },
  { label: "Storage mode", value: "Hybrid", hint: "Local-first, S3-compatible abstraction" },
];

function App() {
  const [status, setStatus] = useState("Checking backend...");
  const [email, setEmail] = useState("researcher@sony.com");
  const [password, setPassword] = useState("password123");
  const [token, setToken] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [uploadResult, setUploadResult] = useState<VideoUploadResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    void healthCheck()
      .then((response) => setStatus(response.status === "ok" ? "Backend online" : "Backend ready"))
      .catch(() => setStatus("Backend unavailable"));
  }, []);

  const canUpload = useMemo(() => Boolean(token && file), [file, token]);

  async function handleLogin() {
    setError("");
    try {
      const nextToken = await login(email, password);
      setToken(nextToken);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    }
  }

  async function handleUpload() {
    if (!file || !token) return;
    setLoading(true);
    setError("");
    try {
      const response = await uploadVideo(file, token);
      setUploadResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen text-slate-100">
      <section className="mx-auto flex min-h-screen max-w-7xl flex-col px-4 py-6 sm:px-6 lg:px-8">
        <div className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-ink-950/80 p-6 shadow-glow lg:p-10">
          <div className="absolute inset-0 bg-grid bg-[size:24px_24px] opacity-20" />
          <div className="relative">
            <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="font-display text-sm uppercase tracking-[0.4em] text-cyan-300/80">
                  Sony Research India
                </p>
                <h1 className="mt-3 max-w-3xl font-display text-4xl font-bold tracking-tight text-white sm:text-6xl">
                  AI Video Intelligence Platform
                </h1>
                <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
                  Upload a video, extract frames, run multimodal analysis, and query the result
                  through search, summary, analytics, and RAG-powered chat.
                </p>
              </div>
              <div className="glass rounded-2xl px-4 py-3 text-sm text-slate-200 shadow-glow">
                <div className="text-xs uppercase tracking-[0.3em] text-slate-400">Status</div>
                <div className="mt-1 font-semibold text-cyan-300">{status}</div>
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-4">
              {metrics.map((metric) => (
                <div key={metric.label} className="glass rounded-2xl p-5">
                  <div className="text-sm text-slate-400">{metric.label}</div>
                  <div className="mt-2 text-3xl font-bold text-white">{metric.value}</div>
                  <div className="mt-2 text-sm leading-6 text-slate-300">{metric.hint}</div>
                </div>
              ))}
            </div>

            <div className="mt-8 grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
              <div className="glass rounded-[1.75rem] p-6">
                <h2 className="font-display text-2xl font-semibold text-white">Control Center</h2>
                <p className="mt-2 text-sm text-slate-300">
                  Authenticate, upload, and trigger asynchronous processing from the same panel.
                </p>

                <div className="mt-6 grid gap-4 md:grid-cols-2">
                  <label className="block">
                    <span className="text-sm text-slate-300">Email</span>
                    <input
                      value={email}
                      onChange={(event) => setEmail(event.target.value)}
                      className="mt-2 w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none transition focus:border-cyan-400/60"
                      placeholder="researcher@sony.com"
                    />
                  </label>
                  <label className="block">
                    <span className="text-sm text-slate-300">Password</span>
                    <input
                      value={password}
                      onChange={(event) => setPassword(event.target.value)}
                      type="password"
                      className="mt-2 w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none transition focus:border-cyan-400/60"
                      placeholder="••••••••"
                    />
                  </label>
                </div>

                <div className="mt-4 flex flex-wrap gap-3">
                  <button
                    onClick={handleLogin}
                    className="rounded-2xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400"
                  >
                    Generate JWT
                  </button>
                  <div className="flex-1 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-xs text-slate-400">
                    {token ? "JWT issued and ready for uploads." : "JWT required for secure video ingestion."}
                  </div>
                </div>

                <div className="mt-6 rounded-[1.5rem] border border-dashed border-white/15 bg-white/5 p-5">
                  <label className="block">
                    <span className="text-sm text-slate-300">Video file</span>
                    <input
                      type="file"
                      accept=".mp4,.avi,.mov,.mkv"
                      onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                      className="mt-3 block w-full text-sm text-slate-300 file:mr-4 file:rounded-2xl file:border-0 file:bg-cyan-500 file:px-4 file:py-2 file:font-semibold file:text-slate-950 hover:file:bg-cyan-400"
                    />
                  </label>
                  <div className="mt-4 flex flex-wrap gap-3">
                    <button
                      onClick={handleUpload}
                      disabled={!canUpload || loading}
                      className="rounded-2xl bg-white px-5 py-3 text-sm font-semibold text-slate-950 transition disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      {loading ? "Uploading..." : "Upload Video"}
                    </button>
                    <button
                      disabled
                      className="rounded-2xl border border-white/10 bg-white/5 px-5 py-3 text-sm text-slate-400"
                    >
                      Process, summarize, search
                    </button>
                  </div>
                </div>

                {error ? (
                  <div className="mt-4 rounded-2xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
                    {error}
                  </div>
                ) : null}

                {uploadResult ? (
                  <div className="mt-4 rounded-2xl border border-emerald-500/20 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-100">
                    Uploaded <span className="font-semibold">{uploadResult.original_filename}</span> with
                    ID <span className="font-semibold">{uploadResult.id}</span>.
                  </div>
                ) : null}
              </div>

              <div className="grid gap-6">
                <div className="glass rounded-[1.75rem] p-6">
                  <h2 className="font-display text-2xl font-semibold text-white">Pipeline Overview</h2>
                  <div className="mt-5 space-y-4">
                    {[
                      ["Ingestion", "Authenticated upload with local-first storage abstraction"],
                      ["Frame Extraction", "Configurable intervals with OpenCV-based metadata"],
                      ["Multimodal Inference", "YOLOv11, Qwen2.5-VL, CLIP, Whisper, OCR"],
                      ["Retrieval", "FAISS and RAG-backed semantic search and chat"],
                    ].map(([title, description]) => (
                      <div key={title} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                        <div className="text-sm font-semibold text-cyan-300">{title}</div>
                        <div className="mt-1 text-sm leading-6 text-slate-300">{description}</div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="glass rounded-[1.75rem] p-6">
                  <h2 className="font-display text-2xl font-semibold text-white">Research Notes</h2>
                  <ul className="mt-4 space-y-3 text-sm leading-6 text-slate-300">
                    <li>• Clear extension seams for custom detectors, VLMs, and embedding backends.</li>
                    <li>• Separate worker path for batch and GPU execution.</li>
                    <li>• Persistent metadata supports offline evaluation and benchmarking.</li>
                    <li>• REST API structure is suitable for product and internal tooling use.</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

export default App;
