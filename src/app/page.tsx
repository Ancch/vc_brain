"use client";

import { Desktop } from "@/components/os/Desktop";
import { useSession, signIn } from "next-auth/react";
import { Loader2 } from "lucide-react";
import { useState } from "react";

export default function Home() {
  const { data: session, status } = useSession();
  const [showForm, setShowForm] = useState<"signin" | "signup" | null>(null);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmedEmail = email.trim().toLowerCase();
    if (!trimmedEmail) {
      setError("Email is required");
      return;
    }
    if (showForm === "signup" && !name.trim()) {
      setError("Name is required for sign up");
      return;
    }

    setSubmitting(true);
    setError("");

    const result = await signIn("credentials", {
      name: showForm === "signup" ? name.trim() : name.trim() || trimmedEmail.split("@")[0],
      email: trimmedEmail,
      redirect: false,
    });

    setSubmitting(false);

    if (result?.error) {
      setError("Could not sign in. Please try again.");
      return;
    }

    // Hard refresh so Desktop loads the new user's profile, not cached state
    window.location.href = "/";
  };

  if (status === "loading") {
    return (
      <div className="flex h-screen w-screen items-center justify-center bg-black">
        <Loader2 className="animate-spin text-gold-400" size={32} />
      </div>
    );
  }

  if (status === "unauthenticated") {
    return (
      <div className="flex h-screen w-screen items-center justify-center bg-black relative overflow-hidden">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-gold-500/10 rounded-full blur-[120px] opacity-50" />
        <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/10 rounded-full blur-[100px]" />

        <div className="z-10 flex flex-col items-center glass-panel p-12 rounded-2xl max-w-md w-full text-center border border-white/10 shadow-2xl">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-gold-400 to-amber-600 p-0.5 mb-6 shadow-lg shadow-gold-500/20">
            <div className="w-full h-full bg-black rounded-2xl flex items-center justify-center">
              <span className="text-2xl font-black text-transparent bg-clip-text bg-gradient-to-br from-gold-200 to-amber-500">VC</span>
            </div>
          </div>

          <h1 className="text-3xl font-bold text-white mb-2 tracking-tight">The VC Brain</h1>
          <p className="text-white/60 text-sm mb-8">
            Deploying $100K Checks in 24 Hours. Intelligent sourcing, screening, and diligence.
          </p>

          {!showForm ? (
            <div className="flex w-full gap-3">
              <button
                onClick={() => setShowForm("signin")}
                className="flex-1 py-3.5 px-4 bg-white hover:bg-gray-100 text-black font-semibold rounded-xl transition-all flex items-center justify-center shadow-xl"
              >
                Sign In
              </button>
              <button
                onClick={() => setShowForm("signup")}
                className="flex-1 py-3.5 px-4 bg-black border border-white/20 hover:bg-white/5 text-white font-semibold rounded-xl transition-all flex items-center justify-center shadow-xl"
              >
                Sign Up
              </button>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="w-full space-y-3">
              {showForm === "signup" && (
                <input
                  type="text"
                  placeholder="Your name"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  required
                  className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-gold-400/50 placeholder:text-white/30"
                />
              )}
              <input
                type="email"
                placeholder="Email address"
                value={email}
                onChange={e => setEmail(e.target.value)}
                required
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-gold-400/50 placeholder:text-white/30"
              />
              {error && <p className="text-xs text-red-400 text-left">{error}</p>}
              <button
                type="submit"
                disabled={submitting}
                className="w-full py-3.5 bg-white hover:bg-gray-100 text-black font-semibold rounded-xl transition-all flex items-center justify-center shadow-xl disabled:opacity-50"
              >
                {submitting ? "Loading..." : showForm === "signup" ? "Create Account" : "Sign In"}
              </button>
              <button
                type="button"
                onClick={() => { setShowForm(null); setName(""); setEmail(""); setError(""); }}
                className="w-full text-xs text-white/40 hover:text-white/60 transition-colors"
              >
                Back
              </button>
            </form>
          )}
        </div>
      </div>
    );
  }

  return <Desktop key={session?.user?.email || "authenticated"} />;
}
