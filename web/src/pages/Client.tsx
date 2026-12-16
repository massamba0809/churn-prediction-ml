import { useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "react-router";
import { AnimatePresence, motion } from "motion/react";
import clsx from "clsx";
import {
  ArrowRight,
  Baby,
  CalendarClock,
  CircleCheck,
  CloudUpload,
  CreditCard,
  Film,
  FileText,
  Flame,
  Headset,
  Heart,
  Landmark,
  Lightbulb,
  Lock,
  Mail,
  Phone,
  PhoneCall,
  Receipt,
  RotateCcw,
  Search,
  ShieldCheck,
  Sparkles,
  Scale,
  TriangleAlert,
  Tv,
  UserRound,
  Wallet,
  Wand2,
  Wifi,
  WifiOff,
  Zap,
  ListChecks,
  Info,
  FlaskConical,
  Gem,
} from "lucide-react";
import { Page } from "../components/Shell";
import { Gauge } from "../components/Gauge";
import { Card, CardHeader, FieldLabel, RiskBadge, Segmented, Skeleton, Slider, ToggleTile } from "../components/ui";
import { SpotClient } from "../illustrations";
import { api, type Customer, type CustomerRecord, type Example, type NetOption, type Prediction } from "../lib/api";
import { EMPTY_CUSTOMER, fmt, riskKey } from "../lib/format";
import { useDebounced, useSettings } from "../lib/settings";

const NET_SERVICES = [
  { key: "OnlineSecurity", label: "Sécurité en ligne", icon: Lock },
  { key: "OnlineBackup", label: "Sauvegarde cloud", icon: CloudUpload },
  { key: "DeviceProtection", label: "Protection appareils", icon: ShieldCheck },
  { key: "TechSupport", label: "Support technique", icon: Headset },
  { key: "StreamingTV", label: "Streaming TV", icon: Tv },
  { key: "StreamingMovies", label: "Streaming films", icon: Film },
] as const;

const PAYMENTS = [
  { value: "Electronic check", label: "Chèque électronique", icon: Receipt },
  { value: "Mailed check", label: "Chèque postal", icon: Mail },
  { value: "Bank transfer (automatic)", label: "Virement automatique", icon: Landmark },
  { value: "Credit card (automatic)", label: "Carte bancaire auto.", icon: CreditCard },
] as const;

const EXAMPLE_STYLE = {
  high: { icon: Flame, tone: "from-rose-500 to-orange-400", ring: "ring-rose-200" },
  edge: { icon: Scale, tone: "from-amber-400 to-yellow-300", ring: "ring-amber-200" },
  loyal: { icon: Gem, tone: "from-emerald-500 to-teal-400", ring: "ring-emerald-200" },
} as const;

/** Mêmes règles de cohérence que l'API (services dépendants). */
function normalize(c: Customer): Customer {
  const d = { ...c };
  for (const { key } of NET_SERVICES) {
    if (d.InternetService === "No") d[key] = "No internet service";
    else if (d[key] === "No internet service") d[key] = "No";
  }
  if (d.PhoneService === "No") d.MultipleLines = "No phone service";
  else if (d.MultipleLines === "No phone service") d.MultipleLines = "No";
  return d;
}

const sameCustomer = (a: Customer, b: Customer) => JSON.stringify(normalize(a)) === JSON.stringify(normalize(b));

type Source = (CustomerRecord & { label?: string }) | null;

export function ClientPage() {
  const { model, threshold } = useSettings();
  const [params, setParams] = useSearchParams();
  const [examples, setExamples] = useState<Example[] | null>(null);
  const [source, setSource] = useState<Source>(null);
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [pred, setPred] = useState<Prediction | null>(null);
  const [loading, setLoading] = useState(false);

  const debThreshold = useDebounced(threshold, 300);

  // Exemples (dépendent du modèle et du seuil pour « à la limite »)
  useEffect(() => {
    api.examples(model, debThreshold).then(setExamples).catch(() => {});
  }, [model, debThreshold]);

  // Client demandé par l'URL (clic depuis le portefeuille), sinon premier exemple
  const indexParam = params.get("index");
  useEffect(() => {
    if (indexParam !== null) {
      api
        .customer(Number(indexParam))
        .then((r) => {
          setSource(r);
          setCustomer(r.customer);
        })
        .catch(() => {});
    }
  }, [indexParam]);
  useEffect(() => {
    if (!customer && indexParam === null && examples?.length) {
      setSource(examples[0]);
      setCustomer(examples[0].customer);
    }
  }, [examples, customer, indexParam]);

  const debCustomer = useDebounced(customer, 200);
  useEffect(() => {
    if (!debCustomer) return;
    const ctrl = new AbortController();
    setLoading(true);
    api
      .predict(model, threshold, normalize(debCustomer), ctrl.signal)
      .then((p) => {
        setPred(p);
        setLoading(false);
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, [debCustomer, model, threshold]);

  const pick = (r: CustomerRecord & { label?: string }) => {
    setSource(r);
    setCustomer(r.customer);
    setParams({}, { replace: true });
  };
  const freeInput = () => {
    setSource(null);
    setCustomer(EMPTY_CUSTOMER);
    setParams({}, { replace: true });
  };
  const set = <K extends keyof Customer>(k: K, v: Customer[K]) => setCustomer((c) => (c ? normalize({ ...c, [k]: v }) : c));

  const modified = !!(source && customer && !sameCustomer(source.customer, customer));

  return (
    <Page>
      {/* Choix du client */}
      <Card className="overflow-hidden">
        <div className="grid items-center gap-6 bg-gradient-to-r from-brand-50/80 via-white to-white p-6 lg:grid-cols-[180px_1fr]">
          <SpotClient className="hidden w-full lg:block" />
          <div>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-semibold tracking-tight text-slate-900">Quel client voulez-vous analyser ?</h2>
                <p className="text-sm text-slate-500">Partez d'un abonné réel du jeu de test, cherchez son identifiant, ou saisissez un profil.</p>
              </div>
              <div className="flex items-center gap-2">
                <CustomerSearch onPick={(i) => api.customer(i).then(pick)} />
                <button
                  onClick={freeInput}
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm font-medium text-slate-700 transition hover:border-brand-200 hover:text-brand-700"
                >
                  <Wand2 className="size-4" /> Saisie libre
                </button>
              </div>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-3">
              {(examples ?? [null, null, null]).map((ex, i) =>
                ex ? (
                  <ExampleCard key={ex.key} ex={ex} threshold={threshold} active={source?.index === ex.index && !params.get("index")} onClick={() => pick(ex)} />
                ) : (
                  <Skeleton key={i} className="h-[74px]" />
                ),
              )}
            </div>
          </div>
        </div>
      </Card>

      <div className="mt-6 grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_400px] 2xl:grid-cols-[minmax(0,1fr)_440px]">
        {/* Formulaire */}
        <div className="space-y-6">
          {customer ? (
            <ClientForm c={customer} set={set} />
          ) : (
            <Card className="space-y-4 p-6">
              <Skeleton className="h-8 w-1/3" />
              <Skeleton className="h-28" />
              <Skeleton className="h-40" />
            </Card>
          )}
        </div>

        {/* Résultat */}
        <div className="space-y-6 lg:sticky lg:top-24">
          <ResultCard pred={pred} loading={loading} source={source} modified={modified} onReset={() => source && setCustomer(source.customer)} />
          {pred && <ExplainCard pred={pred} />}
          {pred && <ActionsCard pred={pred} />}
        </div>
      </div>
    </Page>
  );
}

function ExampleCard({ ex, active, onClick, threshold }: { ex: Example; active: boolean; onClick: () => void; threshold: number }) {
  const s = EXAMPLE_STYLE[ex.key];
  return (
    <motion.button
      whileHover={{ y: -2 }}
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className={clsx(
        "flex items-center gap-3 rounded-2xl border bg-white p-3.5 text-left transition-shadow",
        active ? `border-transparent shadow-lift ring-2 ${s.ring}` : "border-slate-200 hover:shadow-card",
      )}
    >
      <span className={`grid size-11 shrink-0 place-items-center rounded-xl bg-gradient-to-br text-white shadow-sm ${s.tone}`}>
        <s.icon className="size-5" />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-2">
          <span className="text-sm font-semibold text-slate-900">{ex.label}</span>
          <RiskBadge risk={riskKey(ex.score, threshold)} size="sm" />
        </div>
        <div className="mt-0.5 font-mono text-xs text-slate-500">
          {ex.id} · score {Math.round(ex.score * 100)}
        </div>
      </div>
    </motion.button>
  );
}

function CustomerSearch({ onPick }: { onPick: (index: number) => void }) {
  const [q, setQ] = useState("");
  const [hits, setHits] = useState<{ index: number; id: string; churned: boolean }[]>([]);
  const [open, setOpen] = useState(false);
  const deb = useDebounced(q, 180);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (deb.trim().length < 2) return setHits([]);
    api.search(deb).then(setHits).catch(() => {});
  }, [deb]);
  useEffect(() => {
    const close = (e: MouseEvent) => !box.current?.contains(e.target as Node) && setOpen(false);
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  return (
    <div ref={box} className="relative">
      <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-slate-400" />
      <input
        value={q}
        onChange={(e) => {
          setQ(e.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        placeholder="ID client, ex. 5178"
        className="w-52 rounded-xl border border-slate-200 bg-white py-2.5 pr-3 pl-9 text-sm outline-none transition placeholder:text-slate-400 focus:border-brand-300 focus:ring-4 focus:ring-brand-100"
      />
      <AnimatePresence>
        {open && hits.length > 0 && (
          <motion.ul
            initial={{ opacity: 0, y: -4, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -4, scale: 0.98 }}
            className="absolute right-0 z-20 mt-2 w-64 overflow-hidden rounded-xl border border-slate-200 bg-white py-1 shadow-xl"
          >
            {hits.map((h) => (
              <li key={h.index}>
                <button
                  onClick={() => {
                    onPick(h.index);
                    setOpen(false);
                    setQ("");
                  }}
                  className="flex w-full items-center justify-between px-3 py-2 text-left text-sm hover:bg-brand-50"
                >
                  <span className="font-mono text-slate-700">{h.id}</span>
                  <span className={clsx("text-xs", h.churned ? "text-rose-600" : "text-emerald-600")}>{h.churned ? "parti" : "resté"}</span>
                </button>
              </li>
            ))}
          </motion.ul>
        )}
      </AnimatePresence>
    </div>
  );
}

function Section({ icon, title, subtitle, children, delay }: { icon: typeof UserRound; title: string; subtitle: string; children: React.ReactNode; delay?: number }) {
  return (
    <Card delay={delay}>
      <CardHeader icon={icon} title={title} subtitle={subtitle} />
      <div className="p-6 pt-5">{children}</div>
    </Card>
  );
}

function tenureGroup(t: number) {
  if (t <= 6) return "0–6 mois · période critique";
  if (t <= 12) return "7–12 mois";
  if (t <= 24) return "1–2 ans";
  if (t <= 48) return "2–4 ans";
  return "plus de 4 ans · client historique";
}

function ClientForm({ c, set }: { c: Customer; set: <K extends keyof Customer>(k: K, v: Customer[K]) => void }) {
  const yes = (v: string) => v === "Yes";
  const yn = (b: boolean) => (b ? "Yes" : "No") as "Yes" | "No";
  const noInternet = c.InternetService === "No";
  const estimate = Math.round(c.tenure * c.MonthlyCharges);

  return (
    <>
      <Section icon={UserRound} title="Profil" subtitle="Situation personnelle et ancienneté" delay={0.05}>
        <div className="grid gap-5 2xl:grid-cols-[220px_1fr]">
          <div>
            <FieldLabel>Genre</FieldLabel>
            <Segmented
              layoutId="gender"
              value={c.gender}
              onChange={(v) => set("gender", v)}
              options={[
                { value: "Female", label: "Femme" },
                { value: "Male", label: "Homme" },
              ]}
            />
          </div>
          <div>
            <FieldLabel>Foyer</FieldLabel>
            <div className="grid gap-2 sm:grid-cols-3">
              <ToggleTile icon={UserRound} label="Senior (65 ans +)" checked={yes(c.SeniorCitizen)} onChange={(b) => set("SeniorCitizen", yn(b))} />
              <ToggleTile icon={Heart} label="En couple" checked={yes(c.Partner)} onChange={(b) => set("Partner", yn(b))} />
              <ToggleTile icon={Baby} label="Personnes à charge" checked={yes(c.Dependents)} onChange={(b) => set("Dependents", yn(b))} />
            </div>
          </div>
        </div>
        <div className="mt-6">
          <FieldLabel hint={tenureGroup(c.tenure)}>
            Ancienneté : <b className="text-slate-900">{c.tenure} mois</b>
          </FieldLabel>
          <Slider value={c.tenure} min={0} max={72} step={1} onChange={(v) => set("tenure", v)} />
          <div className="mt-1 flex justify-between text-[11px] text-slate-400">
            <span>Nouveau</span>
            <span>1 an</span>
            <span>3 ans</span>
            <span>6 ans</span>
          </div>
        </div>
      </Section>

      <Section icon={Wifi} title="Services souscrits" subtitle="Téléphonie, accès internet et options" delay={0.1}>
        <div className="grid gap-5 md:grid-cols-2">
          <div>
            <FieldLabel>Téléphonie</FieldLabel>
            <div className="grid grid-cols-2 gap-2">
              <ToggleTile icon={Phone} label="Ligne fixe" checked={yes(c.PhoneService)} onChange={(b) => set("PhoneService", yn(b))} />
              <ToggleTile
                icon={PhoneCall}
                label="Lignes multiples"
                disabled={c.PhoneService === "No"}
                checked={c.MultipleLines === "Yes"}
                onChange={(b) => set("MultipleLines", yn(b))}
              />
            </div>
          </div>
          <div>
            <FieldLabel>Accès internet</FieldLabel>
            <Segmented
              layoutId="internet"
              value={c.InternetService}
              onChange={(v) => set("InternetService", v)}
              options={[
                { value: "No", label: "Aucun", icon: WifiOff },
                { value: "DSL", label: "ADSL", icon: Wifi },
                { value: "Fiber optic", label: "Fibre", icon: Zap },
              ]}
            />
          </div>
        </div>
        <div className="mt-5">
          <FieldLabel hint={noInternet ? "Nécessite un accès internet" : undefined}>Options internet</FieldLabel>
          <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
            {NET_SERVICES.map((s) => (
              <ToggleTile
                key={s.key}
                icon={s.icon}
                label={s.label}
                disabled={noInternet}
                checked={c[s.key] === "Yes"}
                onChange={(b) => set(s.key, (b ? "Yes" : "No") as NetOption)}
              />
            ))}
          </div>
        </div>
      </Section>

      <Section icon={FileText} title="Contrat et facturation" subtitle="Engagement, paiement et montants" delay={0.15}>
        <div className="grid gap-5 md:grid-cols-[1fr_auto]">
          <div>
            <FieldLabel>Type de contrat</FieldLabel>
            <Segmented
              layoutId="contract"
              value={c.Contract}
              onChange={(v) => set("Contract", v)}
              options={[
                { value: "Month-to-month", label: "Sans engagement", icon: CalendarClock },
                { value: "One year", label: "1 an" },
                { value: "Two year", label: "2 ans" },
              ]}
            />
          </div>
          <div>
            <FieldLabel>Facture</FieldLabel>
            <ToggleTile icon={FileText} label="Dématérialisée" checked={yes(c.PaperlessBilling)} onChange={(b) => set("PaperlessBilling", yn(b))} />
          </div>
        </div>
        <div className="mt-5">
          <FieldLabel>Moyen de paiement</FieldLabel>
          <div className="grid gap-2 sm:grid-cols-2 2xl:grid-cols-4">
            {PAYMENTS.map((p) => (
              <ToggleTile key={p.value} icon={p.icon} label={p.label} checked={c.PaymentMethod === p.value} onChange={() => set("PaymentMethod", p.value)} />
            ))}
          </div>
        </div>
        <div className="mt-6 grid gap-6 md:grid-cols-2">
          <div>
            <FieldLabel hint="18 à 120 $">
              Mensualité : <b className="text-slate-900">{fmt.money(c.MonthlyCharges, 2)}</b>
            </FieldLabel>
            <Slider value={c.MonthlyCharges} min={18} max={120} step={0.5} onChange={(v) => set("MonthlyCharges", v)} />
          </div>
          <div>
            <FieldLabel
              hint={
                <button onClick={() => set("TotalCharges", estimate)} className="inline-flex items-center gap-1 font-medium text-brand-600 hover:text-brand-700">
                  <Sparkles className="size-3" /> estimer ({fmt.money(estimate)})
                </button>
              }
            >
              Total facturé depuis l'arrivée
            </FieldLabel>
            <div className="relative">
              <Wallet className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-slate-400" />
              <input
                type="number"
                min={0}
                max={20000}
                step={10}
                value={c.TotalCharges}
                onChange={(e) => set("TotalCharges", Math.max(0, Number(e.target.value)))}
                className="w-full rounded-xl border border-slate-200 bg-white py-2.5 pr-10 pl-9 text-sm tabular-nums outline-none transition focus:border-brand-300 focus:ring-4 focus:ring-brand-100"
              />
              <span className="absolute top-1/2 right-3 -translate-y-1/2 text-sm text-slate-400">$</span>
            </div>
          </div>
        </div>
      </Section>
    </>
  );
}

function ResultCard({ pred, loading, source, modified, onReset }: { pred: Prediction | null; loading: boolean; source: Source; modified: boolean; onReset: () => void }) {
  const risk = pred ? riskKey(pred.score, pred.threshold) : "faible";
  return (
    <Card className="relative overflow-hidden">
      <div
        className="absolute inset-x-0 top-0 h-32 opacity-60 transition-colors duration-700"
        style={{ background: `radial-gradient(ellipse at top, ${pred?.alert ? "rgb(244 63 94 / 0.16)" : "rgb(16 185 129 / 0.14)"}, transparent 70%)` }}
      />
      <div className="relative p-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-[13px] font-medium text-slate-500">{source ? "Client" : "Profil saisi"}</div>
            <div className="font-mono text-sm font-semibold text-slate-900">{source?.id ?? "Nouveau client"}</div>
          </div>
          <div className="flex items-center gap-2">
            {loading && <span className="size-2 animate-pulse rounded-full bg-brand-400" />}
            {pred && <RiskBadge risk={risk} />}
          </div>
        </div>

        <div className="mt-4">{pred ? <Gauge score={pred.score} threshold={pred.threshold} /> : <Skeleton className="mx-auto h-40 w-64" />}</div>

        <AnimatePresence mode="wait">
          {pred && (
            <motion.div
              key={pred.alert ? "alert" : "ok"}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              className={clsx(
                "mt-5 flex items-start gap-3 rounded-xl p-3.5 text-sm",
                pred.alert ? "bg-rose-50 text-rose-900 ring-1 ring-rose-100" : "bg-emerald-50 text-emerald-900 ring-1 ring-emerald-100",
              )}
            >
              {pred.alert ? <TriangleAlert className="mt-0.5 size-5 shrink-0 text-rose-600" /> : <CircleCheck className="mt-0.5 size-5 shrink-0 text-emerald-600" />}
              <div>
                <div className="font-semibold">{pred.alert ? "À contacter en priorité" : "Client stable"}</div>
                <div className="mt-0.5 text-[13px] opacity-80">{pred.level.message}</div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {source && (
          <div className="mt-3 flex items-center justify-between gap-2 rounded-xl bg-slate-50 px-3.5 py-2.5 text-[13px] text-slate-600">
            {modified ? (
              <>
                <span className="flex items-center gap-2">
                  <FlaskConical className="size-4 text-brand-500" /> Profil modifié : simulation
                </span>
                <button onClick={onReset} className="inline-flex items-center gap-1 font-medium text-brand-600 hover:text-brand-700">
                  <RotateCcw className="size-3.5" /> Rétablir
                </button>
              </>
            ) : (
              <span className="flex items-center gap-2">
                <Info className="size-4 text-slate-400" /> En réalité, ce client{" "}
                <b className={source.churned ? "text-rose-600" : "text-emerald-600"}>{source.churned ? "est parti" : "est resté"}</b>.
              </span>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}

function ExplainCard({ pred }: { pred: Prediction }) {
  const { model } = useSettings();
  const items = pred.contributions;
  const max = useMemo(() => Math.max(...items.map((c) => Math.abs(c.effect)), 0.01), [items]);
  return (
    <Card delay={0.05}>
      <CardHeader icon={Lightbulb} title="Ce qui pèse sur ce score" subtitle="Écart à un client moyen, en points de logit" />
      <div className="space-y-2.5 p-6 pt-5">
        {items.map((c, i) => {
          const up = c.effect > 0;
          const w = (Math.abs(c.effect) / max) * 50;
          return (
            <motion.div key={c.feature} initial={{ opacity: 0, x: -6 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.03 }}>
              <div className="flex items-baseline justify-between gap-2 text-[13px]">
                <span className="truncate font-medium text-slate-700">{c.variable}</span>
                <span className="shrink-0 text-xs text-slate-400">{c.value}</span>
              </div>
              <div className="relative mt-1 h-2.5 rounded-full bg-slate-100">
                <div className="absolute top-[-3px] bottom-[-3px] left-1/2 w-px bg-slate-300" />
                <motion.div
                  className={clsx("absolute top-0 h-full rounded-full", up ? "left-1/2 bg-gradient-to-r from-rose-400 to-rose-500" : "right-1/2 bg-gradient-to-l from-emerald-400 to-emerald-500")}
                  initial={{ width: 0 }}
                  animate={{ width: `${w}%` }}
                  transition={{ type: "spring", stiffness: 120, damping: 20 }}
                />
              </div>
            </motion.div>
          );
        })}
        <div className="flex justify-between pt-1 text-[11px] font-medium">
          <span className="text-emerald-600">← réduit le risque</span>
          <span className="text-rose-600">augmente le risque →</span>
        </div>
        {model !== "logreg" && (
          <p className="rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-500">Explication calculée avec la régression logistique, le modèle final.</p>
        )}
      </div>
    </Card>
  );
}

function ActionsCard({ pred }: { pred: Prediction }) {
  return (
    <Card delay={0.1}>
      <CardHeader icon={ListChecks} title="Actions recommandées" subtitle="Classées selon ce qui pèse le plus sur le score" />
      <div className="p-6 pt-5">
        {pred.actions.length ? (
          <ol className="space-y-2.5">
            {pred.actions.map((a, i) => (
              <motion.li
                key={a.title}
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.06 }}
                className="flex gap-3 rounded-xl border border-slate-100 p-3.5"
              >
                <span className="grid size-7 shrink-0 place-items-center rounded-lg bg-brand-600 text-xs font-bold text-white">{i + 1}</span>
                <div>
                  <div className="text-sm font-semibold text-slate-900">{a.title}</div>
                  <div className="mt-0.5 text-[13px] text-slate-500">{a.detail}</div>
                </div>
              </motion.li>
            ))}
          </ol>
        ) : (
          <p className="text-sm text-slate-500">Aucune action particulière : profil déjà engagé et protégé.</p>
        )}

        {pred.levers.length > 0 && (
          <div className="mt-5">
            <div className="mb-2.5 flex items-center gap-2 text-[13px] font-semibold text-slate-700">
              <FlaskConical className="size-4 text-brand-500" /> Et si… (estimation du modèle)
            </div>
            <div className="space-y-2">
              {pred.levers.map((l) => (
                <div key={l.titre} className="rounded-xl bg-slate-50 p-3">
                  <div className="flex items-center justify-between gap-2 text-[13px]">
                    <span className="font-medium text-slate-700">{l.titre}</span>
                    <span className={clsx("shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold", l.gain > 0 ? "bg-emerald-100 text-emerald-700" : "bg-slate-200 text-slate-600")}>
                      {l.gain > 0 ? "−" : "+"}
                      {Math.abs(Math.round(l.gain * 100))} pts
                    </span>
                  </div>
                  <div className="mt-2 flex items-center gap-2 text-xs tabular-nums text-slate-500">
                    <span className="w-6 text-right">{Math.round(l.avant * 100)}</span>
                    <div className="relative h-1.5 flex-1 rounded-full bg-slate-200">
                      <motion.div className="absolute h-full rounded-full bg-rose-300" initial={{ width: 0 }} animate={{ width: `${l.avant * 100}%` }} />
                      <motion.div className="absolute h-full rounded-full bg-emerald-500" initial={{ width: 0 }} animate={{ width: `${l.apres * 100}%` }} transition={{ delay: 0.15 }} />
                    </div>
                    <ArrowRight className="size-3" />
                    <span className="w-6 font-semibold text-emerald-700">{Math.round(l.apres * 100)}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}
