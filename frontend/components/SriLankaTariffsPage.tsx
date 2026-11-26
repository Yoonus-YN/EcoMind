"use client";

import { useEffect, useMemo, useState } from "react";
import { BadgeCheck, Building2, Calculator, ExternalLink, Info, MapPin, Save, ShieldCheck, Zap } from "lucide-react";
import { api, currency } from "./api";

type RegionSettings = {
  utility_provider: "CEB" | "LECO";
  province: string;
  district: string;
  building_type: string;
  customer_category: "domestic" | "general_purpose";
  tariff_mode: "block" | "tou";
  language: "en" | "si" | "ta";
};
type RegionData = {
  settings: RegionSettings;
  provinces_and_districts: Record<string, string[]>;
  building_types: { value: string; label: string }[];
  languages: { value: string; label: string }[];
  consumer_categories: { value: string; label: string }[];
};
type TariffCatalog = {
  effective_from: string;
  confirmed_for_period: string;
  status: string;
  profiles: {
    domestic_block: Record<string, { label: string; blocks: { label: string; rate_per_kwh: number; lower_kwh: number; upper_kwh: number | null }[]; fixed_charge?: number; fixed_charge_bands?: { max_monthly_kwh: number; fixed_charge: number }[] }>;
    domestic_tou: { fixed_charge: number; periods: { label: string; hours: string; rate_per_kwh: number }[] };
    general_purpose_gp1: { name: string; bands: { label: string; max_monthly_kwh: number | null; rate_per_kwh: number; fixed_charge: number }[] };
  };
  sources: Record<string, string>;
  notice: string;
};
type Estimate = {
  consumption_kwh: number;
  energy_charge: number;
  fixed_charge: number;
  estimated_total: number;
  currency: string;
  tariff_profile: string;
  billing_days: number;
  breakdown: { label: string; units_kwh: number; rate_per_kwh: number; charge: number }[];
  tariff_notice: string;
};

const defaultRegion: RegionSettings = {
  utility_provider: "CEB", province: "", district: "", building_type: "household",
  customer_category: "domestic", tariff_mode: "block", language: "en",
};

export default function SriLankaTariffsPage({ region, tariff, onRegionSaved }: {
  region: RegionData | null;
  tariff: TariffCatalog | null;
  onRegionSaved: (next: RegionData) => void;
}) {
  const [settings, setSettings] = useState<RegionSettings>(defaultRegion);
  const [saving, setSaving] = useState(false);
  const [calculating, setCalculating] = useState(false);
  const [consumption, setConsumption] = useState("150");
  const [billingDays, setBillingDays] = useState("30");
  const [dayUnits, setDayUnits] = useState("80");
  const [peakUnits, setPeakUnits] = useState("20");
  const [offpeakUnits, setOffpeakUnits] = useState("50");
  const [estimate, setEstimate] = useState<Estimate | null>(null);
  const [message, setMessage] = useState<{ kind: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    if (region?.settings) setSettings(region.settings);
  }, [region]);

  const districtOptions = useMemo(
    () => settings.province ? (region?.provinces_and_districts?.[settings.province] ?? []) : [],
    [region, settings.province],
  );

  const setField = <K extends keyof RegionSettings>(key: K, value: RegionSettings[K]) => {
    setSettings((current) => ({
      ...current,
      [key]: value,
      ...(key === "province" ? { district: "" } : {}),
      ...(key === "customer_category" && value === "general_purpose" ? { tariff_mode: "block" as const } : {}),
    }));
    setMessage(null);
  };

  const saveSettings = async () => {
    setSaving(true); setMessage(null);
    try {
      await api<{ settings: RegionSettings; message: string }>("/api/region", {
        method: "PUT", body: JSON.stringify(settings),
      });
      const next = await api<RegionData>("/api/region");
      onRegionSaved(next);
      setSettings(next.settings);
      setMessage({ kind: "success", text: "Sri Lanka workspace profile saved." });
    } catch (error) {
      setMessage({ kind: "error", text: error instanceof Error ? error.message : "Could not save the workspace profile." });
    } finally { setSaving(false); }
  };

  const calculate = async () => {
    setCalculating(true); setMessage(null);
    try {
      const days = Number(billingDays);
      if (!Number.isInteger(days) || days < 1 || days > 90) throw new Error("Billing days must be between 1 and 90.");
      const body = settings.tariff_mode === "tou"
        ? {
            customer_category: "domestic", tariff_mode: "tou", billing_days: days,
            utility_provider: settings.utility_provider,
            day_kwh: Number(dayUnits), peak_kwh: Number(peakUnits), offpeak_kwh: Number(offpeakUnits),
          }
        : {
            customer_category: settings.customer_category, tariff_mode: "block", billing_days: days,
            utility_provider: settings.utility_provider, consumption_kwh: Number(consumption),
          };
      const values = settings.tariff_mode === "tou" ? [Number(dayUnits), Number(peakUnits), Number(offpeakUnits)] : [Number(consumption)];
      if (values.some((value) => !Number.isFinite(value) || value < 0)) throw new Error("Enter valid non-negative energy values.");
      const result = await api<Estimate>("/api/billing/estimate", { method: "POST", body: JSON.stringify(body) });
      setEstimate(result);
    } catch (error) {
      setMessage({ kind: "error", text: error instanceof Error ? error.message : "Could not calculate the estimate." });
    } finally { setCalculating(false); }
  };

  return (
    <div className="lk-page-stack">
      <section className="panel lk-profile-panel">
        <div className="lk-section-heading">
          <div className="lk-heading-icon"><MapPin size={19}/></div>
          <div><div className="panel-overline">REGIONAL WORKSPACE</div><h3>Sri Lanka energy profile</h3><p>Set the electricity provider and building context used by this local workspace.</p></div>
          <span className="lk-country-pill">LK · LKR</span>
        </div>
        <div className="lk-form-grid">
          <label>Electricity provider<select value={settings.utility_provider} onChange={(e) => setField("utility_provider", e.target.value as RegionSettings["utility_provider"])}><option value="CEB">CEB — Ceylon Electricity Board</option><option value="LECO">LECO — Lanka Electricity Company</option></select></label>
          <label>Province<select value={settings.province} onChange={(e) => setField("province", e.target.value)}><option value="">Select province</option>{Object.keys(region?.provinces_and_districts ?? {}).map((province) => <option key={province} value={province}>{province}</option>)}</select></label>
          <label>District<select value={settings.district} onChange={(e) => setField("district", e.target.value)} disabled={!settings.province}><option value="">Select district</option>{districtOptions.map((district) => <option key={district} value={district}>{district}</option>)}</select></label>
          <label>Building type<select value={settings.building_type} onChange={(e) => setField("building_type", e.target.value)}>{(region?.building_types ?? []).map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
          <label>Customer tariff category<select value={settings.customer_category} onChange={(e) => setField("customer_category", e.target.value as RegionSettings["customer_category"])}><option value="domestic">Domestic D-1</option><option value="general_purpose">General Purpose GP-1 (low voltage)</option></select></label>
          <label>Preferred tariff option<select value={settings.tariff_mode} onChange={(e) => setField("tariff_mode", e.target.value as RegionSettings["tariff_mode"])}><option value="block">Block / volume tariff</option><option value="tou" disabled={settings.customer_category !== "domestic"}>Domestic Time-of-Use (ToU)</option></select></label>
          <label>Preferred language (profile preference only)<select value={settings.language} onChange={(e) => setField("language", e.target.value as RegionSettings["language"])}>{(region?.languages ?? [{value:"en",label:"English"},{value:"si",label:"සිංහල"},{value:"ta",label:"தமிழ்"}]).map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
          <div className="lk-locale-note"><ShieldCheck size={15}/> Currency: LKR (Rs.) · Time zone: Asia/Colombo · Date/time stored in UTC and interpreted in Sri Lanka Standard Time. The current interface is English; Sinhala and Tamil preference values are saved for the next localization release.</div>
        </div>
        <div className="lk-panel-footer"><span className="lk-muted">Select the provider and tariff category printed on your latest electricity bill.</span><button className="button button-primary" onClick={saveSettings} disabled={saving}>{saving ? "Saving…" : <><Save size={14}/> Save Sri Lanka profile</>}</button></div>
        {message && <div className={`lk-message ${message.kind}`}>{message.text}</div>}
      </section>

      <section className="lk-tariff-header panel">
        <div><div className="panel-overline">OFFICIAL TARIFF REFERENCE</div><h3>PUCSL approved electricity tariff schedule</h3><p>Effective 11 May 2026 · Current schedule retained for Q4 2026</p></div>
        <div className="lk-verified"><BadgeCheck size={17}/> Reference verified</div>
      </section>

      <div className="lk-tariff-grid">
        <section className="panel lk-rate-panel">
          <div className="lk-panel-title"><div><h3>Domestic D-1 · Block tariff</h3><p>Rates in Sri Lankan rupees per kWh</p></div><span className="lk-profile-tag">Residential</span></div>
          <div className="lk-tariff-subhead">When total monthly consumption is 0–60 kWh</div>
          <div className="table-wrap"><table><thead><tr><th>INCREMENTAL BLOCK</th><th>ENERGY RATE</th><th>FIXED CHARGE FOR BAND</th></tr></thead><tbody>
            <tr><td>0–30 kWh</td><td><strong>Rs. 5.00/kWh</strong></td><td>Rs. 80</td></tr>
            <tr><td>31–60 kWh</td><td><strong>Rs. 9.00/kWh</strong></td><td>Rs. 210</td></tr>
          </tbody></table></div>
          <div className="lk-tariff-subhead">When total monthly consumption is above 60 and up to 180 kWh</div>
          <div className="table-wrap"><table><thead><tr><th>INCREMENTAL BLOCK</th><th>ENERGY RATE</th><th>FIXED CHARGE FOR BAND</th></tr></thead><tbody>
            <tr><td>First 0–60 kWh</td><td><strong>Rs. 14.00/kWh</strong></td><td>—</td></tr>
            <tr><td>61–90 kWh</td><td><strong>Rs. 20.00/kWh</strong></td><td>Rs. 400</td></tr>
            <tr><td>91–120 kWh</td><td><strong>Rs. 28.00/kWh</strong></td><td>Rs. 1,000</td></tr>
            <tr><td>121–180 kWh</td><td><strong>Rs. 44.00/kWh</strong></td><td>Rs. 1,500</td></tr>
          </tbody></table></div>
          <div className="lk-tariff-subhead">When total monthly consumption is above 180 kWh</div>
          <div className="table-wrap"><table><thead><tr><th>INCREMENTAL BLOCK</th><th>ENERGY RATE</th><th>FIXED CHARGE</th></tr></thead><tbody>
            <tr><td>First 0–180 kWh</td><td><strong>Rs. 32.50/kWh</strong></td><td>—</td></tr>
            <tr><td>Units above 180 kWh</td><td><strong>Rs. 100.00/kWh</strong></td><td>Rs. 2,500</td></tr>
          </tbody></table></div>
          <p className="lk-footnote">The correct rate structure depends on the total monthly consumption band. When total use exceeds 180 kWh, the high-use structure applies to the first 180 kWh as well as units above 180 kWh; it is not a continuation of the 0–180 kWh rates.</p>
        </section>
        <section className="panel lk-rate-panel">
          <div className="lk-panel-title"><div><h3>Domestic optional Time-of-Use</h3><p>For eligible domestic customers on the ToU option</p></div><span className="lk-profile-tag">Time bands</span></div>
          <div className="lk-tou-list">
            <div><span><i className="tou-day"/>Day <small>05:30–18:30</small></span><strong>Rs. 47.00</strong></div>
            <div><span><i className="tou-peak"/>Peak <small>18:30–22:30</small></span><strong>Rs. 106.00</strong></div>
            <div><span><i className="tou-offpeak"/>Off-peak <small>22:30–05:30</small></span><strong>Rs. 33.00</strong></div>
          </div>
          <div className="lk-fixed-line"><span>Monthly fixed charge</span><strong>Rs. 2,500</strong></div>
          <div className="lk-gp-card"><div className="panel-overline">SMALL OFFICE / LOW-VOLTAGE REFERENCE</div><h4>General Purpose GP-1</h4><p>For qualifying 400/230 V supplies with contract demand up to 42 kVA.</p><div className="lk-gp-row"><span>Up to 180 kWh/month</span><strong>Rs. 27/kWh · Rs. 500 fixed</strong></div><div className="lk-gp-row"><span>Above 180 kWh/month</span><strong>Rs. 36/kWh · Rs. 1,600 fixed</strong></div></div>
        </section>
      </div>

      <section className="panel lk-calculator-panel">
        <div className="lk-panel-title"><div className="lk-heading-icon"><Calculator size={19}/></div><div><h3>Sri Lanka electricity bill estimator</h3><p>Uses your selected provider, category, billing days, and tariff option.</p></div></div>
        <div className="lk-calc-controls">
          <label>Billing period (days)<input type="number" min="1" max="90" value={billingDays} onChange={(e) => setBillingDays(e.target.value)}/></label>
          {settings.tariff_mode === "tou" ? <>
            <label>Day consumption (kWh)<input type="number" min="0" step="0.1" value={dayUnits} onChange={(e) => setDayUnits(e.target.value)}/></label>
            <label>Peak consumption (kWh)<input type="number" min="0" step="0.1" value={peakUnits} onChange={(e) => setPeakUnits(e.target.value)}/></label>
            <label>Off-peak consumption (kWh)<input type="number" min="0" step="0.1" value={offpeakUnits} onChange={(e) => setOffpeakUnits(e.target.value)}/></label>
          </> : <label>Total electricity consumption (kWh)<input type="number" min="0" step="0.1" value={consumption} onChange={(e) => setConsumption(e.target.value)}/></label>}
          <button className="button button-primary" onClick={calculate} disabled={calculating}>{calculating ? "Calculating…" : <><Zap size={14}/> Estimate bill</>}</button>
        </div>
        {estimate && <div className="lk-estimate-result"><div className="lk-estimate-total"><span>Estimated total · {estimate.billing_days} billing days</span><strong>{currency(estimate.estimated_total, "LKR")}</strong><small>{estimate.tariff_profile}</small></div><div className="lk-estimate-charges"><div><span>Energy charge</span><strong>{currency(estimate.energy_charge, "LKR")}</strong></div><div><span>Fixed charge</span><strong>{currency(estimate.fixed_charge, "LKR")}</strong></div></div><div className="table-wrap"><table><thead><tr><th>CHARGE COMPONENT</th><th>UNITS</th><th>RATE</th><th>AMOUNT</th></tr></thead><tbody>{estimate.breakdown.map((row, index) => <tr key={`${row.label}-${index}`}><td>{row.label}</td><td>{row.units_kwh.toFixed(2)} kWh</td><td>{currency(row.rate_per_kwh, "LKR")}/kWh</td><td><strong>{currency(row.charge, "LKR")}</strong></td></tr>)}</tbody></table></div><p className="lk-disclaimer">{estimate.tariff_notice}</p></div>}
        {message && <div className={`lk-message ${message.kind}`}>{message.text}</div>}
      </section>

      <section className="lk-source-panel">
        <Info size={16}/><div><strong>Important billing note</strong><p>These are reference calculations, not a replacement for the utility bill. CEB/LECO bills can include arrears, taxes or levies, meter-related charges, concessions, adjustments, and account-specific conditions. The app currently supports Domestic D-1 block, Domestic optional ToU, and low-voltage General Purpose GP-1 only.</p></div>
      </section>
      <div className="lk-source-links"><span>Official references</span><a href="https://www.pucsl.gov.lk/end-user-tariff-decisions/" target="_blank" rel="noreferrer">PUCSL tariff decisions <ExternalLink size={12}/></a><a href="https://www.leco.lk/pages_e.php?id=86" target="_blank" rel="noreferrer">LECO tariff plan <ExternalLink size={12}/></a><a href="https://www.pucsl.gov.lk/calculator/" target="_blank" rel="noreferrer">PUCSL bill calculator <ExternalLink size={12}/></a></div>
      <div className="lk-effective-note">Tariff reference effective {tariff?.effective_from ?? "2026-05-11"} · Q4 2026 status · Provider: {settings.utility_provider}</div>
    </div>
  );
}
