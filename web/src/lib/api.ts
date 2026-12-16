// Client de l'API FastAPI (api/main.py)

export type ModelId = "logreg" | "foret" | "arbre";

export interface Customer {
  gender: "Female" | "Male";
  SeniorCitizen: "No" | "Yes";
  Partner: "No" | "Yes";
  Dependents: "No" | "Yes";
  tenure: number;
  PhoneService: "No" | "Yes";
  MultipleLines: "No" | "Yes" | "No phone service";
  InternetService: "DSL" | "Fiber optic" | "No";
  OnlineSecurity: NetOption;
  OnlineBackup: NetOption;
  DeviceProtection: NetOption;
  TechSupport: NetOption;
  StreamingTV: NetOption;
  StreamingMovies: NetOption;
  Contract: "Month-to-month" | "One year" | "Two year";
  PaperlessBilling: "No" | "Yes";
  PaymentMethod: "Electronic check" | "Mailed check" | "Bank transfer (automatic)" | "Credit card (automatic)";
  MonthlyCharges: number;
  TotalCharges: number;
}
export type NetOption = "No" | "Yes" | "No internet service";

export interface Meta {
  models: { id: ModelId; name: string; short: string; final: boolean }[];
  threshold: number;
  ratio: number;
  dataset: { n_test: number; n_churn: number; churn_rate: number; n_train: number; monthly_revenue: number };
  performance: ({ model: ModelId } & Record<"accuracy" | "precision" | "recall" | "f1" | "roc_auc" | "pr_auc", number>)[];
  figures: { file: string; title: string; caption: string }[];
}

export interface CustomerRecord {
  index: number;
  id: string;
  churned: boolean;
  customer: Customer;
}

export interface Example extends CustomerRecord {
  key: "high" | "edge" | "loyal";
  label: string;
  score: number;
}

export interface Prediction {
  score: number;
  alert: boolean;
  threshold: number;
  level: { name: string; color: string; message: string };
  customer: Customer;
  contributions: { feature: string; variable: string; value: string; effect: number }[];
  actions: { title: string; detail: string }[];
  levers: { titre: string; avant: number; apres: number; gain: number }[];
}

export interface PortfolioCustomer {
  index: number;
  id: string;
  score: number;
  churned: boolean;
  tenure: number;
  contract: Customer["Contract"];
  internet: Customer["InternetService"];
  payment: Customer["PaymentMethod"];
  monthly: number;
}

export interface Portfolio {
  n: number;
  n_churn: number;
  contacted: number;
  confusion: { vp: number; fp: number; fn: number; vn: number };
  recall: number;
  precision: number;
  f1: number;
  cost: number;
  cost_nothing: number;
  optimal_threshold: number;
  monthly_at_risk: number;
  cost_curve: { threshold: number; cost: number }[];
  histogram: { from: number; to: number; stay: number; churn: number }[];
  customers: PortfolioCustomer[];
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) throw new Error(`Erreur ${res.status} sur ${path}`);
  return res.json() as Promise<T>;
}

export const api = {
  meta: () => request<Meta>("/api/meta"),
  examples: (model: ModelId, threshold: number) =>
    request<Example[]>(`/api/examples?model=${model}&threshold=${threshold}`),
  customer: (index: number) => request<CustomerRecord>(`/api/customers/${index}`),
  search: (q: string) =>
    request<{ index: number; id: string; churned: boolean }[]>(`/api/customers?q=${encodeURIComponent(q)}`),
  predict: (model: ModelId, threshold: number, customer: Customer, signal?: AbortSignal) =>
    request<Prediction>("/api/predict", {
      method: "POST",
      body: JSON.stringify({ model, threshold, customer }),
      signal,
    }),
  portfolio: (model: ModelId, threshold: number, ratio: number, signal?: AbortSignal) =>
    request<Portfolio>(`/api/portfolio?model=${model}&threshold=${threshold}&ratio=${ratio}`, { signal }),
};
