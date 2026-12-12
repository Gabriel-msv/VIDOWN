import { getJob, inspectVideo, startDownload } from "./api.js";
import { formatBytes, formatDuration, platformLabel } from "./formatters.js";

const $ = (selector) => document.querySelector(selector);
const inspectForm = $("#inspect-form");
const downloadForm = $("#download-form");
const inspectButton = $("#inspect-button");
const inspectMessage = $("#inspect-message");
const preview = $("#video-preview");
const settings = $("#download-form");
const jobPanel = $("#job-panel");
let currentVideo = null;
let pollTimer = null;

function showMessage(element, message, isError = false) {
  element.textContent = message;
  element.classList.toggle("error-message", isError);
}

function resetJob() {
  if (pollTimer) window.clearTimeout(pollTimer);
  jobPanel.classList.add("hidden");
  $("#download-result").classList.add("hidden");
  $("#job-error").classList.add("hidden");
  $("#progress-bar").style.width = "0%";
  $("#job-percent").textContent = "0%";
}

function renderVideo(data) {
  currentVideo = data;
  $("#preview-title").textContent = data.title;
  $("#preview-platform").textContent = platformLabel(data.platform);
  $("#preview-uploader").textContent = data.uploader || "Fonte pública";
  $("#preview-duration").textContent = formatDuration(data.duration);
  const thumb = $("#preview-thumb");
  if (data.thumbnail) {
    thumb.src = data.thumbnail;
    thumb.classList.remove("hidden");
  } else {
    thumb.removeAttribute("src");
  }
  const quality = $("#quality");
  const available = new Set(data.qualities || ["best"]);
  [...quality.options].forEach((option) => {
    option.disabled = !available.has(option.value);
  });
  quality.value = "best";
  preview.classList.remove("hidden");
  settings.classList.remove("hidden");
  resetJob();
}

inspectForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const url = $("#video-url").value.trim();
  if (!url) return;
  inspectButton.disabled = true;
  inspectButton.querySelector("span").textContent = "Analisando...";
  showMessage(inspectMessage, "Consultando informações públicas do vídeo...");
  preview.classList.add("hidden");
  settings.classList.add("hidden");
  resetJob();
  try {
    const data = await inspectVideo(url);
    renderVideo(data);
    showMessage(inspectMessage, "Vídeo analisado. Agora escolha as opções do arquivo.");
  } catch (error) {
    currentVideo = null;
    showMessage(inspectMessage, error.message, true);
  } finally {
    inspectButton.disabled = false;
    inspectButton.querySelector("span").textContent = "Analisar vídeo";
  }
});

$("#clear-url").addEventListener("click", () => {
  $("#video-url").value = "";
  $("#video-url").focus();
  currentVideo = null;
  preview.classList.add("hidden");
  settings.classList.add("hidden");
  resetJob();
  showMessage(inspectMessage, "");
});

$("#crop-enabled").addEventListener("change", (event) => {
  $("#crop-fields").classList.toggle("hidden", !event.target.checked);
});

$("#output-format").addEventListener("change", (event) => {
  const isAudio = ["mp3", "m4a"].includes(event.target.value);
  $("#quality").disabled = isAudio;
  if (isAudio) $("#quality").value = "best";
});

function validateCrop() {
  if (!( $("#crop-enabled").checked )) return { start_seconds: null, end_seconds: null };
  const start = Number($("#clip-start").value);
  const end = Number($("#clip-end").value);
  if (!$("#clip-start").value || !$("#clip-end").value) throw new Error("Informe o início e o fim do recorte.");
  if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || end <= start) {
    throw new Error("O intervalo informado não é válido.");
  }
  if (end - start > 3600) throw new Error("O recorte não pode ultrapassar 60 minutos.");
  if (currentVideo?.duration && end > currentVideo.duration) throw new Error("O fim do recorte ultrapassa a duração do vídeo.");
  return { start_seconds: start, end_seconds: end };
}

async function pollJob(jobId) {
  try {
    const job = await getJob(jobId);
    const progress = Math.max(0, Math.min(100, Number(job.progress) || 0));
    $("#progress-bar").style.width = `${progress}%`;
    $("#job-percent").textContent = `${progress}%`;
    $("#job-title").textContent = job.title || "Preparando seu arquivo";
    const statusLabels = { queued: "Na fila...", downloading: "Baixando mídia...", processing: "Convertendo e finalizando...", completed: "Arquivo pronto.", failed: "Não foi possível concluir." };
    $("#job-status").textContent = statusLabels[job.status] || "Processando...";
    $("#job-eta").textContent = job.speed ? formatBytes(job.speed) : (job.eta ? `~${Math.ceil(job.eta)}s` : "");
    if (job.status === "completed") {
      $("#progress-bar").style.width = "100%";
      $("#job-percent").textContent = "100%";
      const link = $("#download-result");
      link.href = job.download_url;
      link.classList.remove("hidden");
      $("#download-button").disabled = false;
      $("#download-button").querySelector("span").textContent = "Preparar outro download";
      return;
    }
    if (job.status === "failed") {
      const error = $("#job-error");
      error.textContent = job.error || "Tente novamente com outro link ou formato.";
      error.classList.remove("hidden");
      $("#download-button").disabled = false;
      $("#download-button").querySelector("span").textContent = "Tentar novamente";
      return;
    }
    pollTimer = window.setTimeout(() => pollJob(jobId), 1400);
  } catch (error) {
    const message = $("#job-error");
    message.textContent = error.message;
    message.classList.remove("hidden");
    $("#download-button").disabled = false;
  }
}

downloadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!currentVideo) return;
  const button = $("#download-button");
  button.disabled = true;
  button.querySelector("span").textContent = "Enviando tarefa...";
  resetJob();
  try {
    const crop = validateCrop();
    const payload = {
      url: $("#video-url").value.trim(),
      title: currentVideo.title,
      quality: $("#quality").value,
      output_format: $("#output-format").value,
      ...crop,
    };
    const job = await startDownload(payload);
    jobPanel.classList.remove("hidden");
    $("#job-title").textContent = currentVideo.title;
    button.querySelector("span").textContent = "Download em andamento...";
    pollJob(job.id);
  } catch (error) {
    showMessage(inspectMessage, error.message, true);
    button.disabled = false;
    button.querySelector("span").textContent = "Preparar download";
  }
});
