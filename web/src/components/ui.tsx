import { useEffect, useRef, type ComponentType, type ReactNode } from "react";
import { animate, motion } from "motion/react";
import clsx from "clsx";
import { Check, type LucideProps } from "lucide-react";
import { RISK, type RiskKey } from "../lib/format";

type Icon = ComponentType<LucideProps>;

export function Card({ children, className, delay = 0 }: { children: ReactNode; className?: string; delay?: number }) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, delay, ease: [0.22, 1, 0.36, 1] }}
      className={clsx("rounded-2xl border border-slate-200/70 bg-white shadow-card", className)}
    >
      {children}
    </motion.section>
  );
}

export function CardHeader({ icon: I, title, subtitle, action }: { icon?: Icon; title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-4 px-6 pt-5">
      <div className="flex items-start gap-3">
        {I && (
          <span className="mt-0.5 grid size-9 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-600 ring-1 ring-brand-100">
            <I className="size-[18px]" strokeWidth={2} />
          </span>
        )}
        <div>
          <h3 className="font-semibold tracking-tight text-slate-900">{title}</h3>
          {subtitle && <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>}
        </div>
      </div>
      {action}
    </div>
  );
}

/** Nombre qui s'anime jusqu'à sa nouvelle valeur. */
export function AnimatedNumber({ value, format }: { value: number; format: (v: number) => string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const shown = useRef(0); // valeur affichée : l'animation repart d'ici, même si elle a été interrompue
  const formatRef = useRef(format);
  formatRef.current = format;
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const controls = animate(shown.current, value, {
      duration: 0.9,
      ease: [0.22, 1, 0.36, 1],
      onUpdate: (v) => {
        shown.current = v;
        el.textContent = formatRef.current(v);
      },
    });
    return () => controls.stop();
  }, [value]);
  return (
    <span ref={ref} className="tabular-nums">
      {format(shown.current)}
    </span>
  );
}

export function Segmented<T extends string>({
  value,
  options,
  onChange,
  layoutId,
  size = "md",
}: {
  value: T;
  options: { value: T; label: string; icon?: Icon }[];
  onChange: (v: T) => void;
  layoutId: string;
  size?: "sm" | "md";
}) {
  return (
    <div className="inline-flex w-full rounded-xl bg-slate-100 p-1 ring-1 ring-slate-200/60">
      {options.map((o) => {
        const active = o.value === value;
        return (
          <button
            key={o.value}
            type="button"
            onClick={() => onChange(o.value)}
            className={clsx(
              "relative flex flex-1 items-center justify-center gap-1.5 rounded-lg font-medium transition-colors",
              size === "sm" ? "px-2.5 py-1.5 text-xs" : "px-3 py-2 text-sm",
              active ? "text-slate-900" : "text-slate-500 hover:text-slate-700",
            )}
          >
            {active && (
              <motion.span
                layoutId={layoutId}
                className="absolute inset-0 rounded-lg bg-white shadow-sm ring-1 ring-slate-200"
                transition={{ type: "spring", stiffness: 500, damping: 38 }}
              />
            )}
            {o.icon && <o.icon className="relative size-4" />}
            <span className="relative whitespace-nowrap">{o.label}</span>
          </button>
        );
      })}
    </div>
  );
}

/** Tuile cochable avec icône (services, options). */
export function ToggleTile({
  icon: I,
  label,
  checked,
  onChange,
  disabled,
}: {
  icon: Icon;
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <motion.button
      type="button"
      whileTap={disabled ? undefined : { scale: 0.96 }}
      disabled={disabled}
      onClick={() => onChange(!checked)}
      className={clsx(
        "group relative flex items-center gap-2.5 rounded-xl border px-3 py-2.5 text-left text-sm font-medium transition-all",
        disabled && "cursor-not-allowed opacity-40",
        checked
          ? "border-brand-300 bg-brand-50/70 text-brand-800 shadow-[0_0_0_3px_rgb(99_102_241/0.08)]"
          : "border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:bg-slate-50",
      )}
    >
      <span
        className={clsx(
          "grid size-8 shrink-0 place-items-center rounded-lg transition-colors",
          checked ? "bg-brand-600 text-white" : "bg-slate-100 text-slate-500 group-hover:text-slate-700",
        )}
      >
        <I className="size-4" />
      </span>
      <span className="leading-tight">{label}</span>
      <motion.span
        initial={false}
        animate={{ scale: checked ? 1 : 0, opacity: checked ? 1 : 0 }}
        className="absolute -top-1.5 -right-1.5 grid size-5 place-items-center rounded-full bg-brand-600 text-white ring-2 ring-white"
      >
        <Check className="size-3" strokeWidth={3} />
      </motion.span>
    </motion.button>
  );
}

export function Slider({
  value,
  min,
  max,
  step,
  onChange,
  marker,
  accent = "#4f46e5",
}: {
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
  marker?: { value: number; label: string };
  accent?: string;
}) {
  const pct = ((value - min) / (max - min)) * 100;
  return (
    <div className="relative py-2">
      <div className="absolute inset-x-0 top-1/2 h-2 -translate-y-1/2 rounded-full bg-slate-200" />
      <div
        className="absolute left-0 top-1/2 h-2 -translate-y-1/2 rounded-full transition-[width] duration-75"
        style={{ width: `${pct}%`, background: `linear-gradient(90deg, ${accent}99, ${accent})` }}
      />
      {marker && (
        <div
          className="pointer-events-none absolute top-1/2 -translate-x-1/2 -translate-y-1/2"
          style={{ left: `${((marker.value - min) / (max - min)) * 100}%` }}
          title={marker.label}
        >
          <div className="h-4 w-0.5 rounded bg-emerald-500" />
        </div>
      )}
      <input
        type="range"
        className="range relative"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </div>
  );
}

export function RiskBadge({ risk, size = "md" }: { risk: RiskKey; size?: "sm" | "md" }) {
  const r = RISK[risk];
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 rounded-full font-semibold ring-1 ring-inset",
        r.bg,
        r.text,
        r.ring,
        size === "sm" ? "px-2 py-0.5 text-[11px]" : "px-3 py-1 text-xs",
      )}
    >
      <span className="size-1.5 rounded-full" style={{ background: r.hex }} />
      {r.name}
    </span>
  );
}

export function FieldLabel({ children, hint }: { children: ReactNode; hint?: ReactNode }) {
  return (
    <div className="mb-2 flex items-baseline justify-between gap-2">
      <span className="text-[13px] font-medium text-slate-600">{children}</span>
      {hint && <span className="text-xs text-slate-400">{hint}</span>}
    </div>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={clsx("animate-pulse rounded-xl bg-slate-200/70", className)} />;
}

export function Kpi({
  icon: I,
  label,
  value,
  sub,
  tone = "brand",
  delay = 0,
}: {
  icon: Icon;
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  tone?: "brand" | "emerald" | "rose" | "amber" | "sky";
  delay?: number;
}) {
  const tones = {
    brand: "bg-brand-50 text-brand-600 ring-brand-100",
    emerald: "bg-emerald-50 text-emerald-600 ring-emerald-100",
    rose: "bg-rose-50 text-rose-600 ring-rose-100",
    amber: "bg-amber-50 text-amber-600 ring-amber-100",
    sky: "bg-sky-50 text-sky-600 ring-sky-100",
  };
  return (
    <Card delay={delay} className="group p-5 transition-shadow hover:shadow-lift">
      <div className="flex items-center justify-between">
        <span className="text-[13px] font-medium text-slate-500">{label}</span>
        <span className={clsx("grid size-9 place-items-center rounded-xl ring-1 transition-transform group-hover:scale-110", tones[tone])}>
          <I className="size-[18px]" />
        </span>
      </div>
      <div className="mt-3 text-[28px] font-semibold leading-none tracking-tight text-slate-900">{value}</div>
      {sub && <div className="mt-2 text-xs text-slate-500">{sub}</div>}
    </Card>
  );
}
