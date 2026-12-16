import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, type Meta, type ModelId } from "./api";

interface Settings {
  meta: Meta | null;
  error: string | null;
  model: ModelId;
  setModel: (m: ModelId) => void;
  threshold: number;
  setThreshold: (t: number) => void;
  ratio: number;
  setRatio: (r: number) => void;
}

const Ctx = createContext<Settings | null>(null);

/** Réglages partagés par toutes les pages : modèle, seuil de décision, rapport de coûts. */
export function SettingsProvider({ children }: { children: ReactNode }) {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [model, setModel] = useState<ModelId>("logreg");
  const [threshold, setThreshold] = useState(0.37);
  const [ratio, setRatio] = useState(5);

  useEffect(() => {
    api
      .meta()
      .then((m) => {
        setMeta(m);
        setThreshold(m.threshold);
        setRatio(m.ratio);
      })
      .catch(() => setError("Impossible de joindre l'API. Lancez « uvicorn api.main:app » depuis la racine du dépôt."));
  }, []);

  return (
    <Ctx.Provider value={{ meta, error, model, setModel, threshold, setThreshold, ratio, setRatio }}>
      {children}
    </Ctx.Provider>
  );
}

export function useSettings() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useSettings hors de SettingsProvider");
  return ctx;
}

/** Valeur retardée : évite d'appeler l'API à chaque pixel de slider. */
export function useDebounced<T>(value: T, delay = 220): T {
  const [v, setV] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setV(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return v;
}
