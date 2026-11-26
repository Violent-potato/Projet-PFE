import { useState } from "react";
import { postJson } from "../api.js";

// Étape 2 : reçoit le texte extrait et les corrections détectées par
// l'API (/cv/analyze). Le texte est en lecture seule : les positions des
// corrections (offset/length) ne sont valables que pour ce texte exact.
export default function CvCorrection({ text, language, corrections }) {
  const [accepted, setAccepted] = useState({});
  const [correctedText, setCorrectedText] = useState("");
  const [rewrites, setRewrites] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function run(task) {
    setLoading(true);
    setError("");
    try {
      await task();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const applyCorrections = () =>
    run(async () => {
      // On n'envoie que les corrections réellement choisies
      // ("Ignorer" = valeur vide, refusée par l'API).
      const acceptedSuggestions = Object.fromEntries(
        Object.entries(accepted).filter(([, value]) => value)
      );

      if (Object.keys(acceptedSuggestions).length === 0) {
        throw new Error("Choisissez au moins une correction à appliquer.");
      }

      const data = await postJson("/correction/apply", {
        original_text: text,
        corrections,
        accepted_suggestions: acceptedSuggestions,
      });

      setCorrectedText(data.corrected_text);
      setRewrites([]);
    });

  const rewriteProfessionally = () =>
    run(async () => {
      const data = await postJson("/correction/rewrite", {
        text: correctedText || text,
        language,
      });
      setRewrites(data.suggestions);
    });

  return (
    <section className="cv-step">
      <h2 className="cv-subtitle">Étape 2 : corrections</h2>

      <div className="cv-result">
        <h3>Texte extrait</h3>
        <pre className="cv-extracted">{text}</pre>
      </div>

      {corrections.length === 0 ? (
        <p className="cv-result">Aucune erreur détectée.</p>
      ) : (
        <div className="cv-result">
          <h3>Suggestions de correction ({corrections.length})</h3>

          {corrections.map((item) => (
            <article key={item.id} className="cv-correction">
              <p>
                <strong>Texte détecté :</strong> {item.original}
              </p>
              <p>
                <strong>Explication :</strong> {item.message}
              </p>

              <select
                className="cv-select"
                aria-label={`Correction pour « ${item.original} »`}
                value={accepted[item.id] || ""}
                onChange={(e) =>
                  setAccepted((previous) => ({
                    ...previous,
                    [item.id]: e.target.value,
                  }))
                }
              >
                <option value="">Ignorer cette erreur</option>
                {item.suggestions.map((suggestion) => (
                  <option key={suggestion} value={suggestion}>
                    {suggestion}
                  </option>
                ))}
              </select>
            </article>
          ))}

          <button
            className="cv-button"
            onClick={applyCorrections}
            disabled={loading}
          >
            Appliquer les corrections
          </button>
        </div>
      )}

      {correctedText && (
        <div className="cv-result">
          <h3>Texte corrigé</h3>
          <pre className="cv-extracted">{correctedText}</pre>
        </div>
      )}

      <button
        className="cv-button"
        onClick={rewriteProfessionally}
        disabled={loading}
      >
        {loading ? "Traitement…" : "Proposer une reformulation professionnelle"}
      </button>

      {error && (
        <p role="alert" className="cv-error-banner">
          {error}
        </p>
      )}

      {rewrites.map((item) => (
        <article key={item.rewritten} className="cv-result">
          <h3>Proposition de reformulation</h3>
          <p>
            <strong>Original :</strong> {item.original}
          </p>
          <p>
            <strong>Proposition :</strong> {item.rewritten}
          </p>
          <p>
            <strong>Explication :</strong> {item.explanation}
          </p>
        </article>
      ))}
    </section>
  );
}