import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { ROUTES } from "../constants/routes";
import Button from "../components/common/Button";
import Input from "../components/common/Input";
import Card from "../components/common/Card";
import application_icon from "../assets/application_icon.png";

const Login = () => {
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [isRegistering, setIsRegistering] = useState(false);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const navigate = useNavigate();
  const { login, register } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!email || !password) {
      setError("Please fill in all fields");
      return;
    }

    setIsLoading(true);

    try {
      if (isRegistering) await register({ name, email, password });
      else await login({ email, password });
      navigate(ROUTES.DASHBOARD);
    } catch (requestError) {
      setError(requestError.message || "Unable to sign in.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--color-background)] flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <div className="flex items-center justify-center gap-2">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-400 to-blue-600 rounded-lg flex items-center justify-center shadow-lg overflow-hidden">
            <img
              src={application_icon}
              alt="App Icon"
              className="w-full h-full object-cover"
            />
          </div>
          <span className="font-semibold text-lg tracking-wide">AIDO</span>
        </div>
        <h2 className="text-center text-3xl font-extrabold text-[var(--color-text-main)]">
          {isRegistering ? "Create your account" : "Sign in to your account"}
        </h2>
        <p className="mt-2 text-center text-sm text-gray-600">Or</p>
        <button
          onClick={() => navigate(ROUTES.HOME)}
          className="font-medium text-[var(--color-primary)] hover:text-blue-500"
        >
          return to home page
        </button>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <Card className="py-8 px-4 sm:px-10">
          <form className="space-y-6" onSubmit={handleSubmit}>
            {error && (
              <div className="bg-red-50 border border-red-200 text-[var(--color-danger)] px-4 py-3 rounded-md text-sm">
                {error}
              </div>
            )}

            {isRegistering && (
              <Input
                label="Name"
                id="name"
                autoComplete="name"
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            )}
            <Input
              label="Email address"
              id="email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
            />

            <Input
              label="Password"
              id="password"
              type="password"
              autoComplete="current-password"
              required
              minLength={isRegistering ? 10 : undefined}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={
                isRegistering ? "At least 10 characters" : "Your password"
              }
            />

            <div>
              <Button type="submit" fullWidth disabled={isLoading}>
                {isLoading
                  ? "Please wait..."
                  : isRegistering
                    ? "Create account"
                    : "Sign in"}
              </Button>
            </div>
          </form>
          <button
            type="button"
            onClick={() => {
              setIsRegistering((current) => !current);
              setError("");
            }}
            className="mt-5 w-full text-sm text-[var(--color-primary)] hover:underline"
          >
            {isRegistering
              ? "Already have an account? Sign in"
              : "New to AIDO? Create an account"}
          </button>
        </Card>
      </div>
    </div>
  );
};

export default Login;
