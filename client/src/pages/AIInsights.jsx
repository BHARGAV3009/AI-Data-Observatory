import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { api } from "../services/api";

const AIInsights = () => {
  const [datasets, setDatasets] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [selectedColumns, setSelectedColumns] = useState([]);
  const [scan, setScan] = useState(null);
  const [previousScans, setPreviousScans] = useState([]);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    api.get("/datasets").then(({ datasets: items }) => {
      setDatasets(items);
      setSelectedId(items[0]?.id || "");
      setSelectedColumns((items[0]?.columns || []).filter((column) => column.type === "number").slice(0, 4).map((column) => column.name));
      if (items[0]) api.get(`/datasets/${items[0].id}/anomalies`).then(({ runs }) => setPreviousScans(runs)).catch(() => {});
    }).catch((e) => setError(e.message));
  }, []);
  const selectedDataset = datasets.find((dataset) => dataset.id === selectedId);
  const numericColumns = selectedDataset?.columns.filter((column) => column.type === "number") || [];
  const chooseDataset = (id) => {
    const next = datasets.find((dataset) => dataset.id === id);
    setSelectedId(id);
    setSelectedColumns((next?.columns || []).filter((column) => column.type === "number").slice(0, 4).map((column) => column.name));
    setScan(null);
    setPreviousScans([]);
    api.get(`/datasets/${id}/anomalies`).then(({ runs }) => setPreviousScans(runs)).catch((requestError) => setError(requestError.message));
  };
  const runScan = async () => {
    setError("");
    setScanning(true);
    try {
      const result = await api.post(`/datasets/${selectedId}/anomalies`, { columns: selectedColumns });
      setScan(result.run);
      setPreviousScans((current) => [result.run, ...current].slice(0, 20));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setScanning(false);
    }
  };
  const insights = datasets.flatMap((dataset) => {
    const findings = [];
    if (dataset.quality.missingCells) findings.push({ id: `${dataset.id}-missing`, title: `${dataset.name} has missing values`, detail: `${dataset.quality.missingCells.toLocaleString()} empty cells were found. Review affected columns before using this dataset in a model.`, attention: true });
    if (dataset.quality.duplicateRows) findings.push({ id: `${dataset.id}-duplicates`, title: `${dataset.name} contains repeated rows`, detail: `${dataset.quality.duplicateRows.toLocaleString()} exact duplicate row(s) were found. Confirm whether these represent real repeat events.`, attention: true });
    if (!findings.length) findings.push({ id: `${dataset.id}-clean`, title: `${dataset.name} passed structural checks`, detail: "No missing cells or exact duplicate rows were detected. This does not establish business accuracy or model suitability.", attention: false });
    return findings;
  });
  return <div className="space-y-6"><PageHeader title="AI Insights" subtitle="Review data-quality findings and unusual records." breadcrumbs={[{ label: "Home", href: "/" }, { label: "AI Insights" }]} />
    <div className="callout callout-info text-sm"><strong>What this means:</strong> structural checks find missing or repeated values. The anomaly scan highlights records that look different from the rest; it cannot tell you whether they are wrong or fraudulent.</div>
    {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
    {selectedDataset && <Card title="Exploratory anomaly scan">
      <label className="block text-sm">Dataset<select value={selectedId} onChange={(event) => chooseDataset(event.target.value)} className="ml-3 rounded border border-gray-300 p-2">{datasets.map((dataset) => <option key={dataset.id} value={dataset.id}>{dataset.name}</option>)}</select></label>
      <p className="mt-4 text-sm text-gray-600">Select two or more numeric columns to scan. The model fits on this dataset for exploratory review.</p>
      <div className="my-4 flex flex-wrap gap-3">{numericColumns.map((column) => <label key={column.name} className="flex items-center gap-2 rounded bg-gray-50 px-3 py-2 text-sm"><input type="checkbox" checked={selectedColumns.includes(column.name)} onChange={(event) => setSelectedColumns((current) => event.target.checked ? [...current, column.name] : current.filter((name) => name !== column.name))} />{column.name}</label>)}</div>
      <Button disabled={selectedColumns.length < 2 || scanning} onClick={runScan}>{scanning ? "Scanning…" : "Run anomaly scan"}</Button>
    </Card>}
    {scan && <Card title="Scan results" subtitle={`Inspected ${scan.rowsScanned.toLocaleString()} rows across ${scan.columns.length} selected columns.`}>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className={`metric-tile ${scan.anomalyCount ? "metric-attention" : "metric-good"}`}><p className="text-sm font-medium text-gray-500">Unusual rows to review</p><strong className="mt-2 block text-3xl tabular-nums">{scan.anomalyCount.toLocaleString()}</strong><p className="mt-1 text-xs text-gray-500">{scan.anomalyRate}% of this upload</p></div>
        <div className="metric-tile metric-info"><p className="text-sm font-medium text-gray-500">Columns checked</p><strong className="mt-2 block text-3xl tabular-nums">{scan.columns.length}</strong><p className="mt-1 text-xs text-gray-500">{scan.columns.join(", ")}</p></div>
      </div>
      <div className={`callout mt-5 ${scan.anomalyCount ? "callout-warning" : "callout-success"}`}><strong>{scan.anomalyCount ? "Review these unusual rows" : "No unusual rows found"}</strong><p className="mt-1 text-sm">{scan.anomalyCount ? "These values differ from the pattern in this file. Check them against your source data; unusual does not automatically mean incorrect." : "The scan did not find strong outliers in the selected columns. This does not guarantee every value is correct."}</p></div>
      {scan.sampleAnomalies.length > 0 && <div className="mt-6"><h3 className="mb-3 font-semibold">Sample rows for review</h3><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>CSV row</th><th className="numeric-cell">Isolation Forest score</th><th>Suggested action</th></tr></thead><tbody>{scan.sampleAnomalies.map((item) => <tr key={item.rowNumber}><td className="font-semibold">{item.rowNumber}</td><td className="numeric-cell font-mono">{item.score.toFixed(5)}</td><td><span className="status-pill status-attention">Check source row</span></td></tr>)}</tbody></table></div></div>}
    </Card>}
    {previousScans.length > 0 && <Card title="Recent saved scans" subtitle="Previous outlier reviews for this dataset."><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Run time</th><th className="numeric-cell">Rows checked</th><th className="numeric-cell">Unusual</th><th>Columns</th></tr></thead><tbody>{previousScans.map((run) => <tr key={run.id}><td>{new Date(run.createdAt).toLocaleString()}</td><td className="numeric-cell">{run.rowsScanned.toLocaleString()}</td><td className="numeric-cell"><span className={`status-pill ${run.anomalyCount ? "status-attention" : "status-good"}`}>{run.anomalyCount.toLocaleString()} ({run.anomalyRate}%)</span></td><td>{run.columns.join(", ")}</td></tr>)}</tbody></table></div></Card>}
    {insights.length ? <Card title="What to review" subtitle="Simple checks from each uploaded dataset."><div className="divide-y divide-gray-100">{insights.map((insight) => <div key={insight.id} className="flex gap-3 py-4 first:pt-0 last:pb-0"><span className={`status-pill self-start ${insight.attention ? "status-attention" : "status-good"}`}>{insight.attention ? "Review" : "Clear"}</span><div><h3 className="font-semibold">{insight.title}</h3><p className="mt-1 text-sm text-gray-600">{insight.detail}</p></div></div>)}</div></Card> : !error && <Card title="No insights yet"><p className="text-sm text-gray-500">Upload a CSV to generate explainable structural findings.</p></Card>}
  </div>;
};

export default AIInsights;
