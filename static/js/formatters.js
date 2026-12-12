export function formatDuration(seconds) {
  if (!Number.isFinite(Number(seconds)) || Number(seconds) < 0) return "Duração indisponível";
  const value = Math.floor(Number(seconds));
  const hours = Math.floor(value / 3600);
  const minutes = Math.floor((value % 3600) / 60);
  const remainder = value % 60;
  return hours > 0
    ? `${hours}:${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}`
    : `${minutes}:${String(remainder).padStart(2, "0")}`;
}

export function formatBytes(bytes) {
  if (!Number.isFinite(Number(bytes)) || Number(bytes) <= 0) return "";
  const units = ["B", "KB", "MB", "GB"];
  let value = Number(bytes);
  let index = 0;
  while (value >= 1024 && index < units.length - 1) { value /= 1024; index += 1; }
  return `${value.toFixed(index === 0 ? 0 : 1)} ${units[index]}/s`;
}

export function platformLabel(value = "") {
  const normalized = String(value).toLowerCase();
  if (normalized.includes("youtube")) return "YOUTUBE";
  if (normalized.includes("tiktok")) return "TIKTOK";
  if (normalized.includes("instagram")) return "INSTAGRAM";
  return "VÍDEO ENCONTRADO";
}
