import { useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { useAuth } from "../hooks/useAuth";

const Settings = () => {
  const { user, updateProfile } = useAuth();
  const [name, setName] = useState(user?.name || "");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const save = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");
    try {
      await updateProfile({ name });
      setMessage("Profile updated.");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  };

  return <div className="space-y-6"><PageHeader title="Settings" subtitle="Manage your AIDO account profile." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Settings" }]} />
    <Card title="Profile"><form onSubmit={save} className="max-w-lg space-y-4">
      <label className="block text-sm font-medium">Name<input required minLength="2" maxLength="80" value={name} onChange={(event) => setName(event.target.value)} className="mt-1 block w-full rounded border border-gray-300 p-2" /></label>
      <label className="block text-sm font-medium">Email<input readOnly value={user?.email || ""} className="mt-1 block w-full rounded border border-gray-200 bg-gray-50 p-2 text-gray-500" /></label>
      {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
      {message && <p role="status" className="text-sm text-green-700">{message}</p>}
      <Button type="submit" disabled={saving}>{saving ? "Saving…" : "Save profile"}</Button>
    </form></Card>
  </div>;
};

export default Settings;
