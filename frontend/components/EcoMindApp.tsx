"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ElementType, ReactNode } from "react";
import {
  Activity, AlertTriangle, ArrowDownRight, ArrowRight, ArrowUpRight, BarChart3,
  Bell, BrainCircuit, Building2, CalendarClock, CheckCircle2, ChevronDown,
  ChevronLeft, ChevronRight, CircleHelp, CloudUpload, Download, FileBarChart,
  Gauge, Home, Leaf, Lightbulb, LoaderCircle, Menu, MoreHorizontal, Plus,
  RefreshCw, Search, Settings2, ShieldCheck, Sparkles, TrendingUp, Upload,
  Zap, X, MapPin,
} from "lucide-react";
import {
  Area, AreaChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from "recharts";
import { api, currency } from "./api";
import SriLankaTariffsPage from "./SriLankaTariffsPage";

type PageKey = "overview" | "analytics" | "appliances" | "forecasts" | "anomalies" | "advisor" | "tariffs" | "reports";
type ReadingPoint = { date: string; energy_kwh: number };
type Summary = {
  period_label: string; total_consumption_kwh: number; daily_average_kwh: number;
  previous_period_kwh: number; period_change_percent: number; estimated_monthly_cost: number;
  currency: string; pending_anomalies: number; appliance_count: number; daily_history: ReadingPoint[];
  tariff_is_demo?: boolean;
};
type Appliance = { id: number; name: string; category: string; power_watts: number; quantity: number; hours_per_day: number; flexible_schedule: boolean; estimated_daily_kwh: number };
type Anomaly = { id: number; timestamp: string; energy_kwh: number; expected_kwh: number; score: number; method: string; status: string };
type Recommendation = { title: string; priority: string; description: string; evidence: string };
type Forecast = { model: string; history_days?: number; predictions: { date: string; predicted_kwh: number }[]; metrics?: { mae: number; rmse: number; test_observations: number } | null; note: string };
type Advisor = { fuzzy_analysis: { priority: string; score: number; summary: string; fired_rules: { rule: string; strength: number }[]; memberships: Record<string, Record<string, number>> }; recommendations: Recommendation[]; indicators: Record<string, number>; notice: string };
type Tariff = any;
type Region = any;

const fallbackHistory = Array.from({ length: 30 }, (_, i) => {
  const d = new Date(); d.setDate(d.getDate() - (29 - i));
  return { date: d.toISOString().slice(0, 10), energy_kwh: +(4.7 + Math.sin(i / 2.8) * 0.7 + (i % 6) * 0.12).toFixed(2) };
});
const fallbackSummary: Summary = {
  period_label: "Last 30 days", total_consumption_kwh: 145.5, daily_average_kwh: 4.85,
  previous_period_kwh: 139.6, period_change_percent: 4.2, estimated_monthly_cost: 4902,
  currency: "LKR", pending_anomalies: 2, appliance_count: 7, daily_history: fallbackHistory, tariff_is_demo: false,
};

const navGroups = [
  { label: "WORKSPACE", items: [
    { key: "overview" as PageKey, label: "Overview", icon: Home },
    { key: "analytics" as PageKey, label: "Energy analytics", icon: BarChart3 },
    { key: "appliances" as PageKey, label: "Appliances", icon: Zap },
  ]},
  { label: "INTELLIGENCE", items: [
    { key: "forecasts" as PageKey, label: "AI forecasts", icon: TrendingUp },
    { key: "anomalies" as PageKey, label: "Anomaly monitor", icon: Activity, badge: "2" },
    { key: "advisor" as PageKey, label: "AI energy advisor", icon: BrainCircuit },
  ]},
  { label: "MANAGEMENT", items: [
    { key: "tariffs" as PageKey, label: "Tariff settings", icon: Settings2 },
    { key: "reports" as PageKey, label: "Reports", icon: FileBarChart },
  ]},
];

function dateLabel(value: string) {
  const parsed = new Date(`${value.slice(0, 10)}T12:00:00+05:30`);
  return parsed.toLocaleDateString("en-LK", { timeZone: "Asia/Colombo", month: "short", day: "numeric" });
}
function shortNumber(value: number) {
  return new Intl.NumberFormat("en", { maximumFractionDigits: 1 }).format(value);
}

export default function EcoMindApp() {
  const [page, setPage] = useState<PageKey>("overview");
  const [summary, setSummary] = useState<Summary>(fallbackSummary);
  const [appliances, setAppliances] = useState<Appliance[]>([]);
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [forecast, setForecast] = useState<Forecast | null>(null);
  const [advisor, setAdvisor] = useState<Advisor | null>(null);
  const [tariff, setTariff] = useState<Tariff | null>(null);
  const [region, setRegion] = useState<Region | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [notice, setNotice] = useState<{ type: "success" | "error" | "info"; text: string } | null>(null);
  const [apiOnline, setApiOnline] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const uploadRef = useRef<HTMLInputElement>(null);

  const refresh = useCallback(async () => {
    try {
      const [s, a, an, r, t, regional] = await Promise.all([
        api<Summary>("/api/analytics/summary"),
        api<{ items: Appliance[] }>("/api/appliances"),
        api<{ items: Anomaly[] }>("/api/anomalies"),
        api<{ items: Recommendation[] }>("/api/recommendations"),
        api<Tariff>("/api/tariffs"),
        api<Region>("/api/region"),
      ]);
      setSummary(s); setAppliances(a.items); setAnomalies(an.items); setRecommendations(r.items); setTariff(t); setRegion(regional);
      setApiOnline(true);
    } catch {
      setApiOnline(false);
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => {
    const handleNavigation = (event: Event) => setPage((event as CustomEvent<PageKey>).detail);
    window.addEventListener("ecomind-set-page", handleNavigation);
    return () => window.removeEventListener("ecomind-set-page", handleNavigation);
  }, []);

  const runTask = async (task: string, path: string, body?: object) => {
    setBusy(task); setNotice(null);
    try {
      const result = await api<any>(path, { method: "POST", ...(body ? { body: JSON.stringify(body) } : {}) });
      if (task === "forecast") setForecast(result as Forecast);
      if (task === "anomaly") setAnomalies(result.anomalies.map((item: any, index: number) => ({ ...item, id: Date.now() + index })));
      if (task === "advisor") setAdvisor(result as Advisor);
      setNotice({ type: "success", text: task === "forecast" ? "Forecast completed successfully." : task === "anomaly" ? `Analysis complete. ${result.anomalies.length} unusual pattern(s) identified.` : "AI advisor analysis completed." });
      await refresh();
    } catch (error) {
      setNotice({ type: "error", text: error instanceof Error ? error.message : "The request could not be completed." });
    } finally { setBusy(null); }
  };

  const handleUpload = async (file?: File) => {
    if (!file) return;
    setBusy("upload"); setNotice(null);
    try {
      const form = new FormData(); form.append("file", file);
      const result = await api<{ inserted: number; duplicates: number; rejected: number }>("/api/energy/import", { method: "POST", body: form });
      setNotice({ type: "success", text: `Import complete: ${result.inserted} added, ${result.duplicates} duplicates, ${result.rejected} rejected.` });
      await refresh(); setPage("analytics");
    } catch (error) {
      setNotice({ type: "error", text: error instanceof Error ? error.message : "CSV upload failed." });
    } finally { setBusy(null); if (uploadRef.current) uploadRef.current.value = ""; }
  };

  const downloadCsv = () => {
    const rows = ["date,energy_kwh", ...summary.daily_history.map((item) => `${item.date},${item.energy_kwh}`)];
    const blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob); const anchor = document.createElement("a");
    anchor.href = url; anchor.download = "ecomind-energy-summary.csv"; anchor.click(); URL.revokeObjectURL(url);
  };

  const selectedTitle = navGroups.flatMap((group) => group.items).find((item) => item.key === page)?.label ?? "Overview";
  const trend = summary.daily_history.length ? summary.daily_history : fallbackHistory;
  const applianceMix = useMemo(() => appliances.map((item) => ({ name: item.name, value: item.estimated_daily_kwh })).filter((item) => item.value > 0), [appliances]);

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand-lockup">
          <div className="brand-mark"><Leaf size={21} strokeWidth={2.4} /></div>
          <div><div className="brand-name">ecomind<span>ai</span></div><div className="brand-caption">ENERGY INTELLIGENCE</div></div>
          <button className="icon-button sidebar-close" aria-label="Close menu" onClick={() => setSidebarOpen(false)}><X size={18} /></button>
        </div>
        <div className="workspace-select">
          <div className="workspace-avatar"><Building2 size={17} /></div>
          <div className="workspace-copy"><strong>My workspace</strong><span>Home energy profile</span></div>
          <ChevronDown size={15} className="muted-icon" />
        </div>
        <nav className="side-nav">
          {navGroups.map((group) => <div className="nav-group" key={group.label}>
            <div className="nav-label">{group.label}</div>
            {group.items.map((item) => {
              const Icon = item.icon; return <button key={item.key} className={`nav-item ${page === item.key ? "active" : ""}`} onClick={() => { setPage(item.key); setSidebarOpen(false); }}>
                <Icon size={17} strokeWidth={1.9} /><span>{item.label}</span>{"badge" in item && <span className="nav-badge">{anomalies.length || item.badge}</span>}
              </button>;
            })}
          </div>)}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-tip">
          <div className="tip-icon"><Sparkles size={16} /></div>
          <strong>Make every unit count.</strong>
          <p>Small, informed changes can lead to smarter energy habits.</p>
          <button onClick={() => setPage("advisor")}>Explore AI insights <ArrowRight size={14} /></button>
        </div>
        <div className="profile-row">
          <div className="profile-avatar">YN</div><div className="profile-copy"><strong>Workspace owner</strong><span>Local demo account</span></div><MoreHorizontal size={18} className="muted-icon" />
        </div>
      </aside>

      <main className="main-shell">
        <header className="topbar">
          <div className="topbar-left"><button className="icon-button mobile-menu" onClick={() => setSidebarOpen(true)} aria-label="Open menu"><Menu size={20} /></button><div className="breadcrumb">Workspace <ChevronRight size={14} /> <strong>{selectedTitle}</strong></div></div>
          <div className="topbar-actions">
            <div className={`connection-pill ${apiOnline ? "connected" : "disconnected"}`}><span />{apiOnline ? "API connected" : "Demo preview"}</div>
            <button className="icon-button notification-button" aria-label="Notifications" onClick={() => setPage("anomalies")}><Bell size={18} />{anomalies.length > 0 && <i />}</button>
            <div className="top-avatar">YN</div>
          </div>
        </header>

        <div className="content-wrap">
          <div className="page-heading">
            <div><div className="eyebrow">SRI LANKA ENERGY INTELLIGENCE <span>•</span> {new Date().toLocaleDateString("en-LK", { timeZone: "Asia/Colombo", month: "long", day: "numeric", year: "numeric" })}</div><h1>{page === "overview" ? "Good energy starts with insight." : selectedTitle}</h1><p>{pageDescription(page)}</p></div>
            <div className="heading-actions">
              <button className="button button-secondary" onClick={() => void refresh()} disabled={busy !== null}><RefreshCw size={15} /> Refresh</button>
              <button className="button button-primary" onClick={() => uploadRef.current?.click()} disabled={busy !== null}><Upload size={15} /> Import data</button>
              <input ref={uploadRef} type="file" accept=".csv,text/csv" hidden onChange={(event) => void handleUpload(event.target.files?.[0])} />
            </div>
          </div>

          {notice && <div className={`notice notice-${notice.type}`}><div>{notice.type === "error" ? <AlertTriangle size={17} /> : <CheckCircle2 size={17} />}</div><span>{notice.text}</span><button onClick={() => setNotice(null)} aria-label="Dismiss"><X size={15} /></button></div>}
          {!apiOnline && <div className="demo-banner"><CircleHelp size={15} /><span>Showing preview values. Start the FastAPI backend to load live database data and run the AI modules.</span><code>127.0.0.1:8000</code></div>}

          {page === "overview" && <OverviewPage summary={summary} trend={trend} anomalies={anomalies} recommendations={recommendations} busy={busy} onForecast={() => void runTask("forecast", "/api/forecast/run", { horizon_days: 7 })} onAnomaly={() => void runTask("anomaly", "/api/anomalies/detect")} onAdvisor={() => { setPage("advisor"); void runTask("advisor", "/api/advisor/analyse"); }} onUpload={() => uploadRef.current?.click()} />}
          {page === "analytics" && <AnalyticsPage summary={summary} trend={trend} onDownload={downloadCsv} />}
          {page === "appliances" && <AppliancesPage appliances={appliances} onAdded={() => void refresh()} />}
          {page === "forecasts" && <ForecastPage forecast={forecast} busy={busy} onRun={() => void runTask("forecast", "/api/forecast/run", { horizon_days: 14 })} />}
          {page === "anomalies" && <AnomaliesPage anomalies={anomalies} busy={busy} onRun={() => void runTask("anomaly", "/api/anomalies/detect")} />}
          {page === "advisor" && <AdvisorPage advisor={advisor} busy={busy} onRun={() => void runTask("advisor", "/api/advisor/analyse")} />}
          {page === "tariffs" && <SriLankaTariffsPage tariff={tariff} region={region} onRegionSaved={setRegion} />}
          {page === "reports" && <ReportsPage summary={summary} onDownload={downloadCsv} />}

          <footer className="app-footer"><span>© 2026 EcoMind AI <span className="footer-dot">•</span> Built for Sri Lanka</span><span><ShieldCheck size={13} /> Local-first demo <span className="footer-dot">•</span> Data stays on this device</span></footer>
        </div>
      </main>
    </div>
  );
}

function pageDescription(page: PageKey) {
  const descriptions: Record<PageKey, string> = {
    overview: "A clear view of your energy performance, emerging patterns, and next best actions.",
    analytics: "Explore historical electricity usage and understand how consumption changes over time.",
    appliances: "Understand your appliance mix using the ratings and schedules you have entered.",
    forecasts: "Use historical readings to estimate near-term energy demand.",
    anomalies: "Review unusual measurements identified by the statistical detection engine.",
    advisor: "Explore transparent, rule-based recommendations informed by your energy data.",
    tariffs: "Sri Lankan utility profile, PUCSL tariff references, and local electricity bill estimates.",
    reports: "Export a concise record of your energy performance and analysis.",
  };
  return descriptions[page];
}

function SectionTitle({ title, detail, action }: { title: string; detail?: string; action?: ReactNode }) {
  return <div className="section-title"><div><h2>{title}</h2>{detail && <p>{detail}</p>}</div>{action}</div>;
}

function MetricCard({ label, value, unit, change, icon: Icon, tone = "green", detail }: { label: string; value: string; unit?: string; change?: number; icon: ElementType; tone?: string; detail?: string }) {
  return <div className="metric-card"><div className="metric-top"><span>{label}</span><div className={`metric-icon ${tone}`}><Icon size={18} /></div></div><div className="metric-value">{value}<small>{unit}</small></div><div className="metric-bottom">{change !== undefined ? <span className={`metric-change ${change > 0 ? "negative" : "positive"}`}>{change > 0 ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}{Math.abs(change).toFixed(1)}%</span> : <span className="metric-neutral">Live estimate</span>}<span className="metric-detail">{detail ?? "vs. previous 30 days"}</span></div></div>;
}

function OverviewPage({ summary, trend, anomalies, recommendations, busy, onForecast, onAnomaly, onAdvisor, onUpload }: { summary: Summary; trend: ReadingPoint[]; anomalies: Anomaly[]; recommendations: Recommendation[]; busy: string | null; onForecast: () => void; onAnomaly: () => void; onAdvisor: () => void; onUpload: () => void }) {
  const chartData = trend.map((item) => ({ ...item, label: dateLabel(item.date) }));
  const maxDaily = Math.max(...chartData.map((item) => item.energy_kwh), 1);
  return <>
    <section className="hero-strip"><div className="hero-copy"><div className="hero-kicker"><span className="hero-kicker-dot" /> YOUR ENERGY SNAPSHOT</div><h2>More clarity.<br /><em>Less energy waste.</em></h2><p>Turn everyday electricity readings into useful decisions. Track what matters, identify patterns, and make your next move with confidence.</p><div className="hero-buttons"><button className="button button-light" onClick={onAdvisor}><Sparkles size={15} /> Run AI analysis <ArrowRight size={15} /></button><button className="hero-link" onClick={onUpload}>Upload meter data <CloudUpload size={15} /></button></div></div><div className="hero-art" aria-hidden="true"><div className="orb orb-one"/><div className="orb orb-two"/><div className="energy-ring ring-one"/><div className="energy-ring ring-two"/><div className="hero-leaf"><Leaf size={54} strokeWidth={1.15}/></div><div className="floating-stat"><Zap size={15}/><div><strong>{shortNumber(summary.daily_average_kwh)} kWh</strong><span>Daily average</span></div></div></div></section>

    <div className="metric-grid">
      <MetricCard label="Energy consumed" value={shortNumber(summary.total_consumption_kwh)} unit="kWh" change={summary.period_change_percent} icon={Zap} tone="green" detail="last 30 days" />
      <MetricCard label="Estimated energy cost" value={currency(summary.estimated_monthly_cost, summary.currency)} icon={Gauge} tone="amber" detail="PUCSL tariff reference" />
      <MetricCard label="Daily average" value={shortNumber(summary.daily_average_kwh)} unit="kWh" icon={Activity} tone="blue" detail="consumption per day" />
      <MetricCard label="Pending alerts" value={String(summary.pending_anomalies || anomalies.length)} icon={AlertTriangle} tone="rose" detail="requires review" />
    </div>

    <div className="overview-grid">
      <section className="panel trend-panel"><div className="panel-heading"><div><div className="panel-overline">CONSUMPTION OVERVIEW</div><h3>Energy usage trend</h3><p>Daily electricity consumption over the last 30 days</p></div><button className="select-button" onClick={() => onForecast()} disabled={busy !== null}>{busy === "forecast" ? <LoaderCircle className="spin" size={14}/> : <CalendarClock size={14}/>} Forecast <ChevronDown size={13}/></button></div><div className="chart-legend"><span><i className="legend-dot legend-green"/> Actual consumption</span><span className="legend-unit">kWh / day</span></div><div className="main-chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chartData} margin={{ top: 10, right: 5, left: -18, bottom: 0 }}><defs><linearGradient id="energyFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#15966b" stopOpacity={0.22}/><stop offset="95%" stopColor="#15966b" stopOpacity={0.015}/></linearGradient></defs><CartesianGrid stroke="#edf1ee" vertical={false}/><XAxis dataKey="label" tick={{ fill: "#8b9690", fontSize: 10 }} axisLine={false} tickLine={false} interval={4}/><YAxis tick={{ fill: "#8b9690", fontSize: 10 }} axisLine={false} tickLine={false} domain={[0, Math.ceil(maxDaily * 1.25)]}/><Tooltip contentStyle={{ border: "1px solid #e6ece8", borderRadius: 12, boxShadow: "0 8px 30px rgba(21,48,37,.08)", fontSize: 12 }} formatter={(value) => [`${Number(value).toFixed(2)} kWh`, "Energy"]}/><Area type="monotone" dataKey="energy_kwh" stroke="#12865f" strokeWidth={2.4} fill="url(#energyFill)" activeDot={{ r: 5, strokeWidth: 3, stroke: "#fff" }}/></AreaChart></ResponsiveContainer></div><div className="chart-foot"><span><strong>{shortNumber(summary.total_consumption_kwh)} kWh</strong> total in selected period</span><button className="text-button" onClick={() => window.dispatchEvent(new CustomEvent("ecomind-navigate", { detail: "analytics" }))}>View analytics <ArrowRight size={14}/></button></div></section>

      <section className="panel insight-panel"><div className="panel-heading"><div><div className="panel-overline">INTELLIGENCE CENTRE</div><h3>Recommended next steps</h3><p>Actions based on available energy data</p></div><div className="sparkle-mark"><Sparkles size={17}/></div></div><div className="insight-list">
        {(recommendations.length ? recommendations.slice(0, 3) : [
          { title: "Review your recent usage", priority: "medium", description: "Compare your latest readings with the previous month to spot changes in routine.", evidence: "Starter recommendation" },
          { title: "Check flexible appliances", priority: "medium", description: "Review whether flexible appliance tasks can be scheduled more efficiently.", evidence: "Appliance profile" },
          { title: "Keep your meter data current", priority: "low", description: "Regular readings help improve forecasts and anomaly detection.", evidence: "Data quality" },
        ]).map((item, index) => <div className="insight-item" key={`${item.title}-${index}`}><div className={`insight-number ${item.priority === "high" ? "high" : ""}`}>0{index + 1}</div><div className="insight-copy"><div className="insight-title-row"><strong>{item.title}</strong><span className={`priority-tag priority-${item.priority}`}>{item.priority}</span></div><p>{item.description}</p></div><ArrowRight size={15} className="insight-arrow"/></div>)}
      </div><button className="insight-footer" onClick={onAdvisor}>Open AI energy advisor <ArrowRight size={14}/></button></section>
    </div>

    <div className="lower-grid"><section className="panel quick-panel"><SectionTitle title="Quick actions" detail="Move from insight to action."/><div className="quick-actions"><button onClick={onUpload}><div className="quick-icon pale-green"><Upload size={18}/></div><strong>Import readings</strong><span>Upload energy CSV</span><ArrowRight size={14}/></button><button onClick={onForecast}><div className="quick-icon pale-blue"><TrendingUp size={18}/></div><strong>Run forecast</strong><span>Predict energy demand</span><ArrowRight size={14}/></button><button onClick={onAnomaly}><div className="quick-icon pale-amber"><Activity size={18}/></div><strong>Scan for anomalies</strong><span>Find unusual patterns</span><ArrowRight size={14}/></button></div></section>
    <section className="panel alerts-panel"><SectionTitle title="Recent alerts" detail="Measurements that may need a closer look." action={<span className="subtle-count">{anomalies.length} found</span>}/>{anomalies.length ? <div className="alert-list">{anomalies.slice(0, 3).map((item) => <div className="alert-row" key={item.id}><div className="alert-symbol"><AlertTriangle size={16}/></div><div className="alert-description"><strong>Unusual usage detected</strong><span>{dateLabel(item.timestamp)} · {item.energy_kwh.toFixed(1)} kWh recorded</span></div><span className="alert-score">{item.score.toFixed(1)}σ</span></div>)}</div> : <div className="empty-mini"><CheckCircle2 size={17}/> No saved alerts yet. Run an anomaly scan to begin.</div>}<button className="text-button alert-link" onClick={() => window.dispatchEvent(new CustomEvent("ecomind-navigate", { detail: "anomalies" }))}>View anomaly monitor <ArrowRight size={14}/></button></section></div>
  </>;
}

function AnalyticsPage({ summary, trend, onDownload }: { summary: Summary; trend: ReadingPoint[]; onDownload: () => void }) {
  return <><div className="metric-grid compact-grid"><MetricCard label="30-day consumption" value={shortNumber(summary.total_consumption_kwh)} unit="kWh" icon={Zap}/><MetricCard label="Average per day" value={shortNumber(summary.daily_average_kwh)} unit="kWh" icon={Activity}/><MetricCard label="Period change" value={`${summary.period_change_percent > 0 ? "+" : ""}${summary.period_change_percent}%`} icon={TrendingUp} tone="amber" detail="vs. previous period"/><MetricCard label="Estimated cost" value={currency(summary.estimated_monthly_cost, summary.currency)} icon={Gauge} tone="blue"/></div><section className="panel large-chart-panel"><SectionTitle title="Daily consumption" detail="Historical energy measurements, aggregated by calendar day." action={<button className="button button-secondary button-small" onClick={onDownload}><Download size={14}/> Export CSV</button>}/><div className="large-chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend.map((x) => ({ ...x, label: dateLabel(x.date) }))} margin={{ top: 15, right: 12, left: -15, bottom: 0 }}><defs><linearGradient id="analyticsFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#15966b" stopOpacity={0.2}/><stop offset="100%" stopColor="#15966b" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#edf1ee" vertical={false}/><XAxis dataKey="label" tick={{ fill: "#8b9690", fontSize: 11 }} axisLine={false} tickLine={false}/><YAxis tick={{ fill: "#8b9690", fontSize: 11 }} axisLine={false} tickLine={false}/><Tooltip formatter={(value) => [`${Number(value).toFixed(2)} kWh`, "Energy"]}/><Area dataKey="energy_kwh" type="monotone" stroke="#12865f" strokeWidth={2.5} fill="url(#analyticsFill)"/></AreaChart></ResponsiveContainer></div></section><section className="panel table-panel"><SectionTitle title="Recent daily readings" detail="Latest daily totals from the connected energy dataset."/><div className="table-wrap"><table><thead><tr><th>DATE</th><th>ENERGY CONSUMPTION</th><th>DATA STATUS</th></tr></thead><tbody>{[...trend].slice(-12).reverse().map((item) => <tr key={item.date}><td>{new Date(`${item.date}T12:00:00+05:30`).toLocaleDateString("en-LK", { timeZone: "Asia/Colombo", day: "numeric", month: "short", year: "numeric" })}</td><td><strong>{item.energy_kwh.toFixed(2)} kWh</strong></td><td><span className="table-status"><i/> Recorded</span></td></tr>)}</tbody></table></div></section></>;
}

function AppliancesPage({ appliances, onAdded }: { appliances: Appliance[]; onAdded: () => void }) {
  const [presets, setPresets] = useState<any[]>([]);
  const [selectedPreset, setSelectedPreset] = useState("ceiling_fan");
  const [quantity, setQuantity] = useState("1");
  const [hours, setHours] = useState("8");
  const [saving, setSaving] = useState(false);
  const [presetMessage, setPresetMessage] = useState("");
  useEffect(() => { void api<{items:any[]}>("/api/appliances/presets").then((result) => setPresets(result.items)).catch(() => setPresets([])); }, []);
  const addPreset = async () => {
    setSaving(true); setPresetMessage("");
    try {
      await api("/api/appliances/from-preset", { method: "POST", body: JSON.stringify({ preset_id: selectedPreset, quantity: Number(quantity), hours_per_day: Number(hours) }) });
      setPresetMessage("Sri Lankan appliance preset added. Check its rated power against the appliance label.");
      onAdded();
    } catch (error) { setPresetMessage(error instanceof Error ? error.message : "Could not add appliance."); }
    finally { setSaving(false); }
  };
  const total = appliances.reduce((sum, item) => sum + item.estimated_daily_kwh, 0);
  const colors = ["#18845f", "#6bb99a", "#edb65e", "#7193bb", "#b3a1d2", "#d58c79"];
  return <><section className="panel lk-appliance-add"><div className="lk-panel-title"><div className="lk-heading-icon"><Zap size={18}/></div><div><h3>Sri Lankan appliance catalogue</h3><p>Start with common household appliances, then adjust the ratings to match your own equipment.</p></div></div><div className="lk-appliance-form"><label>Appliance preset<select value={selectedPreset} onChange={(event) => setSelectedPreset(event.target.value)}>{presets.map((item) => <option key={item.id} value={item.id}>{item.name} · {item.name_si} · {item.name_ta} · {item.power_watts} W</option>)}</select></label><label>Quantity<input type="number" min="1" max="10000" value={quantity} onChange={(event) => setQuantity(event.target.value)}/></label><label>Hours per day<input type="number" min="0" max="24" step="0.25" value={hours} onChange={(event) => setHours(event.target.value)}/></label><button className="button button-primary" onClick={addPreset} disabled={saving || !presets.length}>{saving ? "Adding…" : <><Plus size={14}/> Add appliance</>}</button></div>{presetMessage && <div className="lk-message success">{presetMessage}</div>}<p className="lk-footnote">Preset wattages are typical planning estimates only. Actual power varies by model, age, usage, and appliance efficiency. Use the nameplate rating or a measured value where available.</p></section><div className="metric-grid compact-grid"><MetricCard label="Registered appliances" value={String(appliances.length)} icon={Zap}/><MetricCard label="Estimated daily usage" value={shortNumber(total)} unit="kWh" icon={Activity}/><MetricCard label="Flexible schedules" value={String(appliances.filter((x) => x.flexible_schedule).length)} icon={CalendarClock}/><MetricCard label="Always-on devices" value={String(appliances.filter((x) => !x.flexible_schedule).length)} icon={ShieldCheck}/></div><div className="appliance-layout"><section className="panel table-panel"><SectionTitle title="Appliance inventory" detail="Estimates are based on rated power and user-entered operating hours."/><div className="table-wrap"><table><thead><tr><th>APPLIANCE</th><th>RATED POWER</th><th>USAGE / DAY</th><th>EST. ENERGY</th><th>SCHEDULING</th></tr></thead><tbody>{appliances.map((item) => <tr key={item.id}><td><div className="appliance-name"><span className="appliance-dot" style={{ background: colors[item.id % colors.length] }}/><div><strong>{item.name}</strong><small>{item.category} · Qty {item.quantity}</small></div></div></td><td>{item.power_watts.toLocaleString()} W</td><td>{item.hours_per_day} h</td><td><strong>{item.estimated_daily_kwh.toFixed(2)} kWh</strong></td><td><span className={`schedule-tag ${item.flexible_schedule ? "flexible" : "fixed"}`}>{item.flexible_schedule ? "Flexible" : "Fixed"}</span></td></tr>)}</tbody></table>{!appliances.length && <div className="empty-state">No appliances are registered. Add appliance data through the backend API to begin.</div>}</div></section><section className="panel mix-panel"><SectionTitle title="Estimated energy mix" detail="Daily estimates by appliance."/><div className="donut-wrap"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={appliances} dataKey="estimated_daily_kwh" nameKey="name" innerRadius={65} outerRadius={94} paddingAngle={3} stroke="none">{appliances.map((item, index) => <Cell key={item.id} fill={colors[index % colors.length]}/>)}</Pie><Tooltip formatter={(value) => [`${Number(value).toFixed(2)} kWh`, "Daily estimate"]}/></PieChart></ResponsiveContainer><div className="donut-center"><strong>{total.toFixed(1)}</strong><span>kWh / day</span></div></div><div className="mix-legend">{appliances.map((item, index) => <div key={item.id}><span><i style={{ background: colors[index % colors.length] }}/>{item.name}</span><strong>{item.estimated_daily_kwh.toFixed(2)}</strong></div>)}</div></section></div><div className="info-note"><CircleHelp size={16}/><span>Appliance estimates are not meter measurements. Actual energy use may differ depending on duty cycle, efficiency, settings, and operating conditions.</span></div></>;
}

function ForecastPage({ forecast, busy, onRun }: { forecast: Forecast | null; busy: string | null; onRun: () => void }) {
  return <><section className="panel feature-panel"><div className="feature-icon feature-green"><TrendingUp size={21}/></div><div className="feature-copy"><div className="panel-overline">PREDICTIVE ANALYTICS</div><h3>See what your energy demand could look like next.</h3><p>Run the forecasting engine against your saved daily consumption history. With enough observations, the system trains a Random Forest model and evaluates it on a chronological holdout; shorter datasets use a transparent seasonal baseline.</p></div><button className="button button-primary" onClick={onRun} disabled={busy !== null}>{busy === "forecast" ? <LoaderCircle className="spin" size={15}/> : <Sparkles size={15}/>} Run 14-day forecast</button></section>{forecast ? <><div className="metric-grid compact-grid"><MetricCard label="Forecast horizon" value={String(forecast.predictions.length)} unit="days" icon={CalendarClock}/><MetricCard label="Average forecast" value={shortNumber(forecast.predictions.reduce((s, x) => s + x.predicted_kwh, 0) / Math.max(1, forecast.predictions.length))} unit="kWh/day" icon={Activity}/><MetricCard label="MAE (holdout)" value={forecast.metrics ? shortNumber(forecast.metrics.mae) : "—"} unit={forecast.metrics ? "kWh" : "N/A"} icon={Gauge}/><MetricCard label="Model" value={forecast.model.includes("Random") ? "Random Forest" : "Baseline"} icon={BrainCircuit} tone="blue" detail={`${forecast.history_days ?? "Historical"} days of history`}/></div><section className="panel large-chart-panel"><SectionTitle title="Predicted energy demand" detail="Forecast values are estimates, not guaranteed outcomes."/><div className="large-chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={forecast.predictions.map((x) => ({ ...x, label: dateLabel(x.date) }))}><defs><linearGradient id="forecastFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7193bb" stopOpacity={0.24}/><stop offset="100%" stopColor="#7193bb" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#edf1ee" vertical={false}/><XAxis dataKey="label" tick={{ fill: "#8b9690", fontSize: 11 }} axisLine={false} tickLine={false}/><YAxis tick={{ fill: "#8b9690", fontSize: 11 }} axisLine={false} tickLine={false}/><Tooltip formatter={(value) => [`${Number(value).toFixed(2)} kWh`, "Predicted"]}/><Area dataKey="predicted_kwh" type="monotone" stroke="#6688ad" strokeWidth={2.5} fill="url(#forecastFill)"/></AreaChart></ResponsiveContainer></div></section><div className="info-note"><CircleHelp size={16}/><span>{forecast.note} {forecast.metrics ? `Holdout MAE ${forecast.metrics.mae} kWh and RMSE ${forecast.metrics.rmse} kWh across ${forecast.metrics.test_observations} observations.` : "More historical data is needed for a meaningful holdout evaluation."}</span></div></> : <div className="empty-large"><div className="empty-illustration"><TrendingUp size={34}/></div><h3>No forecast has been generated</h3><p>Run the forecasting engine to create a demand estimate using your latest readings.</p><button className="button button-primary" onClick={onRun} disabled={busy !== null}><Sparkles size={15}/> Generate forecast</button></div>}</>;
}

function AnomaliesPage({ anomalies, busy, onRun }: { anomalies: Anomaly[]; busy: string | null; onRun: () => void }) {
  return <><section className="feature-panel panel"><div className="feature-icon feature-amber"><Activity size={21}/></div><div className="feature-copy"><div className="panel-overline">PATTERN MONITORING</div><h3>Find readings that deserve a second look.</h3><p>The detector aggregates readings by day and applies robust statistical scoring. Isolation Forest can supplement the statistical check where enough data is available.</p></div><button className="button button-primary" onClick={onRun} disabled={busy !== null}>{busy === "anomaly" ? <LoaderCircle className="spin" size={15}/> : <Activity size={15}/>} Run anomaly scan</button></section><section className="panel table-panel"><SectionTitle title="Detected patterns" detail="Review unusual measurements before drawing conclusions." action={<span className="subtle-count">{anomalies.length} result(s)</span>}/>{anomalies.length ? <div className="table-wrap"><table><thead><tr><th>DATE</th><th>OBSERVED</th><th>BASELINE</th><th>ROBUST SCORE</th><th>STATUS</th></tr></thead><tbody>{anomalies.map((item, index) => <tr key={`${item.timestamp}-${index}`}><td>{new Date(`${item.timestamp.slice(0, 10)}T12:00:00+05:30`).toLocaleDateString("en-LK", { timeZone: "Asia/Colombo", day: "numeric", month: "short", year: "numeric" })}</td><td><strong>{item.energy_kwh.toFixed(2)} kWh</strong></td><td>{item.expected_kwh.toFixed(2)} kWh</td><td><span className="score-pill">{item.score.toFixed(2)}</span></td><td><span className={`status-pill ${item.status === "reviewed" ? "status-reviewed" : "status-pending"}`}>{item.status.replace("_", " ")}</span></td></tr>)}</tbody></table></div> : <div className="empty-state">No saved anomalies yet. Run a scan on your energy readings.</div>}</section><div className="info-note"><AlertTriangle size={16}/><span>An anomaly is an unusual measurement compared with the dataset. It is not proof of a faulty appliance, meter tampering, or an electrical safety issue.</span></div></>;
}

function AdvisorPage({ advisor, busy, onRun }: { advisor: Advisor | null; busy: string | null; onRun: () => void }) {
  return <><section className="feature-panel panel"><div className="feature-icon feature-purple"><BrainCircuit size={21}/></div><div className="feature-copy"><div className="panel-overline">EXPLAINABLE DECISION SUPPORT</div><h3>Understand the reasoning behind each recommendation.</h3><p>The fuzzy inference module evaluates normalized consumption, cost, and anomaly indicators using a transparent demonstration rule base.</p></div><button className="button button-primary" onClick={onRun} disabled={busy !== null}>{busy === "advisor" ? <LoaderCircle className="spin" size={15}/> : <Sparkles size={15}/>} Run AI advisor</button></section>{advisor ? <><div className="advisor-score-panel"><div><div className="panel-overline">FUZZY PRIORITY ASSESSMENT</div><h2 className="advisor-priority">{advisor.fuzzy_analysis.priority}<span> priority</span></h2><p>{advisor.fuzzy_analysis.summary}</p></div><div className="score-circle"><strong>{Math.round(advisor.fuzzy_analysis.score * 100)}</strong><span>priority score</span></div></div><section className="panel recommendations-panel"><SectionTitle title="Recommended actions" detail="Each action includes the evidence used to create it."/>{advisor.recommendations.map((item, index) => <div className="recommendation-row" key={item.title}><div className="recommendation-index">0{index + 1}</div><div className="recommendation-content"><div className="recommendation-head"><strong>{item.title}</strong><span className={`priority-tag priority-${item.priority}`}>{item.priority}</span></div><p>{item.description}</p><div className="evidence-line"><ShieldCheck size={13}/>{item.evidence}</div></div></div>)}</section><section className="panel rules-panel"><SectionTitle title="Fuzzy rules that fired" detail="Rule strengths are shown from 0.00 to 1.00."/>{advisor.fuzzy_analysis.fired_rules.length ? advisor.fuzzy_analysis.fired_rules.map((rule) => <div className="rule-row" key={rule.rule}><div><span>{rule.rule}</span><div className="rule-track"><i style={{ width: `${rule.strength * 100}%` }}/></div></div><strong>{rule.strength.toFixed(2)}</strong></div>) : <div className="empty-state">No fuzzy rules fired for the current indicator values.</div>}</section><div className="info-note"><CircleHelp size={16}/><span>{advisor.notice} The rule base is an initial research prototype and should be validated with domain experts before operational use.</span></div></> : <div className="empty-large"><div className="empty-illustration purple"><BrainCircuit size={34}/></div><h3>Your energy advisor is ready</h3><p>Run an analysis to evaluate available energy indicators and generate explainable recommendations.</p><button className="button button-primary" onClick={onRun} disabled={busy !== null}><Sparkles size={15}/> Analyse my energy</button></div>}</>;
}

function ReportsPage({ summary, onDownload }: { summary: Summary; onDownload: () => void }) {
  return <><section className="report-hero panel"><div className="report-icon"><FileBarChart size={24}/></div><div><div className="panel-overline">REPORT CENTRE</div><h3>Your energy summary, ready to export.</h3><p>Export the current 30-day energy history as CSV, or use your browser's print dialog to save this report view as PDF.</p></div></section><section className="panel report-preview"><div className="report-preview-head"><div><div className="brand-mini"><Leaf size={15}/> EcoMind AI</div><h2>Energy performance summary</h2><p>Generated {new Date().toLocaleDateString("en-LK", { timeZone: "Asia/Colombo", year: "numeric", month: "long", day: "numeric" })}</p></div><span className="report-chip">DEMO REPORT</span></div><div className="report-stats"><div><span>Total consumption</span><strong>{summary.total_consumption_kwh.toFixed(2)} kWh</strong></div><div><span>Daily average</span><strong>{summary.daily_average_kwh.toFixed(2)} kWh</strong></div><div><span>Estimated cost</span><strong>{currency(summary.estimated_monthly_cost, summary.currency)}</strong></div><div><span>Period change</span><strong>{summary.period_change_percent > 0 ? "+" : ""}{summary.period_change_percent}%</strong></div></div><div className="report-notes"><strong>Method and limitations</strong><p>Consumption totals are based on imported or demonstration meter readings. The displayed cost uses the current configurable tariff profile. Estimates are not official utility bills. Check data completeness and tariff validity before using this report for decisions.</p></div><div className="report-actions"><button className="button button-secondary" onClick={onDownload}><Download size={15}/> Download CSV</button><button className="button button-primary" onClick={() => window.print()}><FileBarChart size={15}/> Print / Save PDF</button></div></section></>;
}

// Navigate from cards without coupling the dashboard components to the app router.
if (typeof window !== "undefined" && !(window as any).__ecomindNavigationBound) {
  (window as any).__ecomindNavigationBound = true;
  window.addEventListener("ecomind-navigate", (event: Event) => {
    const page = (event as CustomEvent<PageKey>).detail;
    window.dispatchEvent(new CustomEvent("ecomind-set-page", { detail: page }));
  });
}
