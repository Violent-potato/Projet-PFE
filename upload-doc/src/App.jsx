
import { useRef, useState } from "react";
import "./App.css";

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

const FORMAT_ERROR =
  "Impossible d'importer le CV : seuls les formats PDF et DOCX sont acceptés.";

const styles = {
  box: {
    width: "100%",
    boxSizing: "border-box",
  },
  dropzone: {
    minHeight: "160px",
    border: "2px dashed #b8b8b8",
    borderRadius: "12px",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    padding: "24px",
    cursor: "pointer",
    textAlign: "center",
  },
  dropzoneActive: {
    borderColor: "#2563eb",
    backgroundColor: "#eff6ff",
  },
  fileName: {
    fontWeight: "600",
    overflowWrap: "anywhere",
  },
  hint: {
    color: "#666",
  },
};

function isValidFile(file) {
  return (
    file &&
    ACCEPTED_EXTENSIONS.some((extension) =>
      file.name.toLowerCase().endsWith(extension)
    )
  );
}

function formatValue(value) {
  if (value == null) return "Aucune information";

  if (typeof value === "string" || typeof value === "number") {
    return String(value);
  }

  return JSON.stringify(value, null, 2);
}

export default function App() {
  const inputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const selectFile = (selectedFile) => {
    if (!selectedFile) return;

    if (!isValidFile(selectedFile)) {
      setError(FORMAT_ERROR);
      setResult(null);

      if (inputRef.current) {
        inputRef.current.value = "";
      }

      return;
    }

    setFile(selectedFile);
    setError("");
    setResult(null);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);

    const droppedFile = e.dataTransfer.files[0];
    selectFile(droppedFile);
  };

  const handleSelect = (e) => {
    const selectedFile = e.target.files[0];
    selectFile(selectedFile);
  };

  const removeFile = () => {
    setFile(null);
    setError("");
    setResult(null);

    if (inputRef.current) {
      inputRef.current.value = "";
    }
  };

  const handleUpload = async () => {
    if (!file || isUploading) return;

    if (!isValidFile(file)) {
      setError(FORMAT_ERROR);
      setResult(null);
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setIsUploading(true);
    setError("");
    setResult(null);

    try {
      const apiUrl = (
        import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
      ).replace(/\/$/, "");

      const response = await fetch(
        `${apiUrl}/api/cv/full-analysis`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Erreur lors du traitement du CV."
        );
      }

      if (data.status !== "success") {
        throw new Error(
          data.message || "L'analyse du CV n'a pas abouti."
        );
      }

      setResult(data);
    } catch (uploadError) {
      setError(
        uploadError.message || "Impossible de contacter l'API."
      );
    } finally {
      setIsUploading(false);
    }
  };

  const sections = result?.sections || {};
  const corrections = result?.grammar?.corrections || [];
  const suggestions = result?.rewriting?.suggestions || [];
  const warnings = result?.warnings || [];

  return (
    <main className="cv-page">
      <section className="cv-container">
        <h1 className="cv-title">
          Étape 1 : importez votre CV
        </h1>

        <div
          style={{
            ...styles.box,
            ...styles.dropzone,
            ...(isDragging ? styles.dropzoneActive : {}),
          }}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={(e) => {
            if (!e.currentTarget.contains(e.relatedTarget)) {
              setIsDragging(false);
            }
          }}
          onDrop={handleDrop}
          onClick={() => {
            if (!file) inputRef.current?.click();
          }}
          role="button"
          tabIndex={0}
          aria-label="Sélectionner un CV au format PDF ou DOCX"
          onKeyDown={(e) => {
            if (
              !file &&
              (e.key === "Enter" || e.key === " ")
            ) {
              e.preventDefault();
              inputRef.current?.click();
            }
          }}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            onChange={handleSelect}
            style={{ display: "none" }}
          />

          {file ? (
            <div>
              <p style={styles.fileName}>{file.name}</p>

              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  removeFile();
                }}
                aria-label="Supprimer le fichier"
                title="Supprimer le fichier"
              >
                <TrashIcon />
              </button>
            </div>
          ) : (
            <p style={styles.hint}>
              Glissez un document ici ou cliquez pour le choisir
              <br />
              Formats acceptés : PDF et DOCX
            </p>
          )}
        </div>

        <button
          type="button"
          className="cv-button"
          onClick={handleUpload}
          disabled={!file || isUploading}
        >
          {isUploading ? "Analyse en cours…" : "Importer"}
        </button>

        <div className="cv-error-slot">
          {error && (
            <p role="alert" className="cv-error-banner">
              {error}
            </p>
          )}
        </div>

        {result && (
          <div className="cv-result">
            <h2>Résultat de l'analyse</h2>

            <p>
              <strong>Fichier :</strong>{" "}
              {result.filename || file?.name}
            </p>

            <p>
              <strong>Format :</strong> {result.format || "Non précisé"}
            </p>

            <p>
              <strong>Caractères :</strong>{" "}
              {result.character_count ?? "Non précisé"}
            </p>

            {result.page_count != null && (
              <p>
                <strong>Pages :</strong> {result.page_count}
              </p>
            )}

            {result.language && (
              <p>
                <strong>Langue :</strong> {result.language}
              </p>
            )}

            <hr />

            <h3>Sections détectées</h3>

            {Object.keys(sections).length > 0 ? (
              Object.entries(sections).map(([section, content]) => (
                <div key={section}>
                  <h4>{section}</h4>
                  <pre className="cv-extracted">
                    {formatValue(content)}
                  </pre>
                </div>
              ))
            ) : (
              <p>Aucune section détectée.</p>
            )}

            <hr />

            <h3>Corrections grammaticales</h3>

            <p>
              Nombre de corrections :{" "}
              {result.grammar?.correction_count ?? corrections.length}
            </p>

            {corrections.length > 0 ? (
              corrections.map((correction, index) => (
                <pre key={index} className="cv-extracted">
                  {formatValue(correction)}
                </pre>
              ))
            ) : (
              <p>Aucune correction proposée.</p>
            )}

            <hr />

            <h3>Suggestions de reformulation</h3>

            {result.rewriting?.provider && (
              <p>
                <strong>Fournisseur :</strong>{" "}
                {result.rewriting.provider}
              </p>
            )}

            {result.rewriting?.is_simulated && (
              <p className="cv-warning">
                Les reformulations affichées sont simulées et ne
                correspondent pas encore à une véritable IA.
              </p>
            )}

            {suggestions.length > 0 ? (
              suggestions.map((suggestion, index) => (
                <pre key={index} className="cv-extracted">
                  {formatValue(suggestion)}
                </pre>
              ))
            ) : (
              <p>Aucune suggestion de reformulation.</p>
            )}

            {warnings.length > 0 && (
              <>
                <hr />
                <h3>Avertissements</h3>

                {warnings.map((warning, index) => (
                  <p key={index} className="cv-warning">
                    {formatValue(warning)}
                  </p>
                ))}
              </>
            )}

            {result.analysis_errors &&
              result.analysis_errors.length > 0 && (
                <>
                  <hr />
                  <h3>Erreurs d'analyse</h3>

                  {result.analysis_errors.map((item, index) => (
                    <p key={index} className="cv-warning">
                      {formatValue(item)}
                    </p>
                  ))}
                </>
              )}
          </div>
        )}
      </section>
    </main>
  );
}
