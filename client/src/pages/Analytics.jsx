import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { api } from "../services/api";

const Analytics = () => {
  const [datasets, setDatasets] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    api.get("/datasets").then(({ datasets: items }) => { setDatasets(items); setSelectedId(items[0]?.id || ""); }).catch((e) => setError(e.message));
  }, []);
  const dataset = datasets.find((item) => item.id === selectedId);
  const numeric = dataset?.columns.filter((column) => column.type === "number") || [];
  const ask = async (event) => {
    event.preventDefault();
    setAsking(true);
    setError("");
    try { setAnswer(await api.post(`/datasets/${selectedId}/questions`, { question })); }
    catch (requestError) { setError(requestError.message); }
    finally { setAsking(false); }
  };
  return <div className="space-y-6">
    <PageHeader title="Analytics" subtitle="Explore dataset shape, column types, and sample records." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Analytics" }]} />
    {datasets.length > 0 && <label className="block text-sm">Dataset<select value={selectedId} onChange={(event) => { setSelectedId(event.target.value); setAnswer(null); }} className="ml-3 rounded border border-gray-300 p-2">{datasets.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>}
    {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
    {dataset ? <>
      <div className="grid gap-4 sm:grid-cols-3"><Card title="Rows"><strong className="text-2xl">{dataset.rowCount.toLocaleString()}</strong></Card><Card title="Columns"><strong className="text-2xl">{dataset.columnCount}</strong></Card><Card title="Numeric columns"><strong className="text-2xl">{numeric.length}</strong></Card></div>
      {numeric.length > 0 && <Card title="Numeric summary" subtitle="Typical values and range for each numeric column."><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Column</th><th className="numeric-cell">Minimum</th><th className="numeric-cell">Median</th><th className="numeric-cell">Average</th><th className="numeric-cell">Maximum</th></tr></thead><tbody>{numeric.map((column) => <tr key={column.name}><td className="font-semibold">{column.name}</td><td className="numeric-cell">{column.stats?.min?.toLocaleString() ?? "—"}</td><td className="numeric-cell">{column.stats?.median?.toLocaleString() ?? "—"}</td><td className="numeric-cell">{column.stats?.mean?.toLocaleString(undefined, { maximumFractionDigits: 4 }) ?? "—"}</td><td className="numeric-cell">{column.stats?.max?.toLocaleString() ?? "—"}</td></tr>)}</tbody></table></div></Card>}
      <Card title="Data preview" subtitle="First 10 rows from this file."><div className="table-wrap"><table className="data-table min-w-full"><thead><tr>{dataset.columns.map((column) => <th key={column.name}>{column.name}</th>)}</tr></thead><tbody>{dataset.preview.map((row, index) => <tr key={index}>{dataset.columns.map((column) => <td key={column.name} className="max-w-48 truncate">{row[column.name] || <span className="text-gray-400">Missing</span>}</td>)}</tr>)}</tbody></table></div></Card>
      <Card title="Ask this dataset"><p className="mb-3 text-xs text-gray-500">Answers are computed locally from the saved profile. No dataset content is sent to an external AI service.</p><form onSubmit={ask} className="flex flex-col gap-3 sm:flex-row"><input value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={300} minLength={3} required placeholder="e.g. What is the average amount?" className="min-w-0 flex-1 rounded border border-gray-300 p-2 text-sm" /><Button type="submit" disabled={asking}>{asking ? "Checking…" : "Ask"}</Button></form>{answer && <div className="mt-4 rounded bg-gray-50 p-3 text-sm"><p>{answer.answer}</p>{answer.evidence && <p className="mt-2 text-xs text-gray-500">Evidence: {JSON.stringify(answer.evidence)}</p>}</div>}</Card>
    </> : !error && <Card title="No dataset selected"><p className="text-sm text-gray-500">Upload a CSV to explore its records.</p></Card>}
  </div>;
};

export default Analytics;
