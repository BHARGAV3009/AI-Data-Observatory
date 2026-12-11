import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import { api } from "../services/api";

const DataQuality = () => {
  const [datasets, setDatasets] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [error, setError] = useState("");
  useEffect(() => {
    api.get("/datasets").then(({ datasets: items }) => { setDatasets(items); setSelectedId(items[0]?.id || ""); }).catch((e) => setError(e.message));
  }, []);
  const dataset = datasets.find((item) => item.id === selectedId);

  return <div className="space-y-6">
    <PageHeader title="Data Quality" subtitle="Inspect measurable completeness and duplicate-row checks." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Data Quality" }]} />
    {datasets.length > 0 && <label className="block text-sm">Dataset<select value={selectedId} onChange={(event) => setSelectedId(event.target.value)} className="ml-3 rounded border border-gray-300 p-2">{datasets.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>}
    {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
    {dataset ? <>
      <p className="callout callout-info text-sm">{dataset.quality.completeness}% of the dataset’s cells contain a value. Missing and repeated rows are shown below so you can decide what to review.</p>
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="metric-tile metric-good"><p className="text-sm font-medium text-gray-500">Complete cells</p><strong className="mt-2 block text-3xl tabular-nums">{dataset.quality.completeness}%</strong><p className="mt-1 text-xs text-gray-500">Higher is better</p></div>
        <div className={`metric-tile ${dataset.quality.missingCells ? "metric-attention" : "metric-good"}`}><p className="text-sm font-medium text-gray-500">Missing cells</p><strong className="mt-2 block text-3xl tabular-nums">{dataset.quality.missingCells.toLocaleString()}</strong><p className="mt-1 text-xs text-gray-500">{dataset.quality.missingCells ? "Review affected columns" : "No missing values found"}</p></div>
        <div className={`metric-tile ${dataset.quality.duplicateRows ? "metric-attention" : "metric-good"}`}><p className="text-sm font-medium text-gray-500">Repeated rows</p><strong className="mt-2 block text-3xl tabular-nums">{dataset.quality.duplicateRows.toLocaleString()}</strong><p className="mt-1 text-xs text-gray-500">{dataset.quality.duplicateRows ? "Check if repeats are expected" : "No exact repeats found"}</p></div>
      </div>
      <Card title="Column checks" subtitle="Missing values and unique values are counted for each column."><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Column</th><th>Detected type</th><th className="numeric-cell">Missing</th><th className="numeric-cell">Unique values</th></tr></thead><tbody>{dataset.columns.map((column) => <tr key={column.name}><td className="font-semibold">{column.name}</td><td><span className="status-pill status-info">{column.type}</span></td><td className={`numeric-cell ${column.missing ? "text-orange-700" : "text-green-700"}`}>{column.missing.toLocaleString()}</td><td className="numeric-cell">{column.unique.toLocaleString()}</td></tr>)}</tbody></table></div><p className="mt-4 text-xs text-gray-500">These checks measure structure. They cannot confirm that values are accurate or valid for your business.</p></Card>
    </> : !error && <Card title="No dataset selected"><p className="text-sm text-gray-500">Upload a CSV to calculate its quality profile.</p></Card>}
  </div>;
};

export default DataQuality;
