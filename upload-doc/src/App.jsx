import { useRef, useState } from "react";
import "./App.css";
import CvCorrection from "./components/CvCorrection.jsx";
import { postForm } from "./api.js";

//trashcan pour l'option de retirer le doc déposé
function TrashIcon({ size = 22 }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M10 11v6" />
      <path d="M14 11v6" />
      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6" />
      <path d="M3 6h18" />
      <path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
    </svg>
  );
}

const ACCEPTED_EXTENSIONS = [".pdf", ".docx"];
const FORMAT_ERROR = "Impossible d'importer le CV, format non supporté";

const hasSupportedExtension = (name) =>
  ACCEPTED_EXTENSIONS.some((ext) => name.toLowerCase().endsWith(ext));

export default function App() {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [language, setLanguage] = useState("fr");
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");
  const [errorKey, setErrorKey] = useState(0);
  const [result, setResult] = useState(null);
  const [analysisId, setAnalysisId] = useState(0);

  const showError = (message) => {
    setError(message);
    setErrorKey((k) => k + 1);
  };

  const selectFile = (selectedFile) => {
    if (!selectedFile) return;

    if (!hasSupportedExtension(selectedFile.name)) {
      showError(FORMAT_ERROR);
      return;
    }

    setFile(selectedFile);
    setError("");
    setResult(null);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    selectFile(e.dataTransfer.files[0]);
  };

  const handleSelect = (e) => {
    selectFile(e.target.files[0]);
    e.target.value = ""; //permet de choisir le même fichier
  };

  //option pour retirer le fichier déposé
  const removeFile = () => {
    setFile(null);
    setError("");
    setResult(null);
  };

  const handleZoneAction = () =>
    file ? removeFile() : inputRef.current.click();

  // Envoie le CV à l'API : extraction du texte + détection des erreurs
  const handleUpload = async () => {
    if (!file || isUploading) return;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("language", language);
    setIsUploading(true);
    setError("");
    setResult(null);

    try {
      const data = await postForm(
        "/cv/analyze",
        formData,
        "Erreur lors de l'analyse du CV."
      );

      if (!data.text) {
        throw new Error(
          data.warnings?.[0] || "Aucun texte extractible dans ce document."
        );
      }

      setResult(data);
      setAnalysisId((id) => id + 1);
    } catch (uploadError) {
      showError(uploadError.message);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <main className="cv-page">
      <section className="cv-container">
        <h1 className="cv-title">Étape 1 : importez votre CV</h1>

        <div className="cv-card">
          <div
            className={`cv-dropzone${isDragging ? " is-dragging" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            onClick={handleZoneAction}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => e.key === "Enter" && handleZoneAction()}
          >
            <input
              ref={inputRef}
              type="file"
              accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              onChange={handleSelect}
              style={{ display: "none" }}
            />
            {file ? (
              <>
                <p className="cv-file-name">{file.name}</p>
                <span className="cv-veil">
                  <TrashIcon /> Retirer
                </span>
              </>
            ) : (
              <p className="cv-hint">
                Glissez un document ici ou cliquez pour le choisir
              </p>
            )}
          </div>

          <select
            className="cv-select"
            aria-label="Langue du CV"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            disabled={isUploading}
          >
            <option value="fr">CV en français</option>
            <option value="en">CV en anglais</option>
          </select>

          <button
            className="cv-button"
            onClick={handleUpload}
            disabled={!file || isUploading}
          >
            {isUploading ? "Analyse…" : "Importer et analyser"}
          </button>

          <div className="cv-error-slot">
            {error && (
              <p key={errorKey} role="alert" className="cv-error-banner">
                {error}
              </p>
            )}
          </div>
        </div>

        {result && (
          <>
            <p className="cv-summary">
              {result.format} · {result.character_count} caractères
              {result.page_count != null && ` · ${result.page_count} page(s)`}
            </p>
            {result.warnings.map((warning) => (
              <p key={warning} className="cv-warning">
                {warning}
              </p>
            ))}
            <CvCorrection
              key={analysisId}
              text={result.text}
              language={result.language}
              corrections={result.corrections}
            />
          </>
        )}
      </section>
    </main>
  );
}