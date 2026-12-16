import type { Customer } from "./api";

const nf = (digits = 0) => new Intl.NumberFormat("fr-FR", { maximumFractionDigits: digits, minimumFractionDigits: digits });

export const fmt = {
  int: (v: number) => nf(0).format(v),
  dec: (v: number, d = 2) => nf(d).format(v),
  pct: (v: number, d = 0) => `${nf(d).format(v * 100)} %`,
  money: (v: number, d = 0) => `${nf(d).format(v)} $`,
};

export const LABELS: Record<string, string> = {
  "Month-to-month": "Mensuel",
  "One year": "1 an",
  "Two year": "2 ans",
  "Electronic check": "Chèque électronique",
  "Mailed check": "Chèque postal",
  "Bank transfer (automatic)": "Virement auto.",
  "Credit card (automatic)": "Carte bancaire auto.",
  "Fiber optic": "Fibre",
  DSL: "ADSL",
  No: "Aucun",
};
export const label = (v: string) => LABELS[v] ?? v;

export type RiskKey = "faible" | "modere" | "eleve" | "critique";

export const RISK: Record<RiskKey, { name: string; text: string; bg: string; ring: string; hex: string }> = {
  faible: { name: "Faible", text: "text-emerald-700", bg: "bg-emerald-50", ring: "ring-emerald-600/20", hex: "#10b981" },
  modere: { name: "Modéré", text: "text-amber-700", bg: "bg-amber-50", ring: "ring-amber-600/20", hex: "#f59e0b" },
  eleve: { name: "Élevé", text: "text-orange-700", bg: "bg-orange-50", ring: "ring-orange-600/20", hex: "#f97316" },
  critique: { name: "Critique", text: "text-rose-700", bg: "bg-rose-50", ring: "ring-rose-600/20", hex: "#e11d48" },
};

/** Même règle que churn.scoring.risk_level. */
export function riskKey(score: number, threshold: number): RiskKey {
  if (score >= Math.max(0.7, threshold + 0.25)) return "critique";
  if (score >= threshold) return "eleve";
  if (score >= threshold * 0.6) return "modere";
  return "faible";
}

export function toCsv(rows: Record<string, string | number | boolean>[]): string {
  if (!rows.length) return "";
  const cols = Object.keys(rows[0]);
  const esc = (v: unknown) => {
    const s = String(v);
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return [cols.join(";"), ...rows.map((r) => cols.map((c) => esc(r[c])).join(";"))].join("\n");
}

export function download(filename: string, content: string, type = "text/csv;charset=utf-8") {
  const blob = new Blob(["﻿" + content], { type });
  const url = URL.createObjectURL(blob);
  const a = Object.assign(document.createElement("a"), { href: url, download: filename });
  a.click();
  URL.revokeObjectURL(url);
}

export const EMPTY_CUSTOMER: Customer = {
  gender: "Female",
  SeniorCitizen: "No",
  Partner: "No",
  Dependents: "No",
  tenure: 12,
  PhoneService: "Yes",
  MultipleLines: "No",
  InternetService: "Fiber optic",
  OnlineSecurity: "No",
  OnlineBackup: "No",
  DeviceProtection: "No",
  TechSupport: "No",
  StreamingTV: "No",
  StreamingMovies: "No",
  Contract: "Month-to-month",
  PaperlessBilling: "Yes",
  PaymentMethod: "Electronic check",
  MonthlyCharges: 75,
  TotalCharges: 900,
};
