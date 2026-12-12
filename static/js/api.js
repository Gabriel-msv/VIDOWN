async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = payload.detail || "Não foi possível concluir a solicitação.";
    throw new Error(typeof message === "string" ? message : "Verifique os dados e tente novamente.");
  }
  return payload;
}

export function inspectVideo(url) {
  return requestJson("/api/inspect", { method: "POST", body: JSON.stringify({ url }) });
}

export function startDownload(payload) {
  return requestJson("/api/download", { method: "POST", body: JSON.stringify(payload) });
}

export function getJob(jobId) {
  return requestJson(`/api/jobs/${encodeURIComponent(jobId)}`);
}
