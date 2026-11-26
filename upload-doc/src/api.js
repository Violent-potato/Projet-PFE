export const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// FastAPI renvoie "detail" sous plusieurs formes : texte, {code, message}
// (erreurs d'extraction) ou liste (erreurs de validation).
export function errorMessage(detail, fallback = "Erreur API") {
  if (typeof detail === "string" && detail) return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join(" ") || fallback;
  }
  if (detail && typeof detail.message === "string") return detail.message;
  return fallback;
}

async function request(path, options, fallback) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Impossible de contacter l'API.");
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(errorMessage(data.detail, fallback));
  return data;
}

export function postJson(path, body) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function postForm(path, formData, fallback) {
  return request(path, { method: "POST", body: formData }, fallback);
}