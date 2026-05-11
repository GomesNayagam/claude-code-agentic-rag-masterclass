import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { supabase } from "../lib/supabase";

export default function AuthCallback() {
  const nav = useNavigate();
  useEffect(() => {
    // detectSessionInUrl handles the hash/code automatically; wait for state.
    const { data: sub } = supabase.auth.onAuthStateChange((event) => {
      if (event === "SIGNED_IN") nav("/", { replace: true });
    });
    // If already signed in (e.g., reload), redirect immediately.
    supabase.auth.getSession().then(({ data }) => {
      if (data.session) nav("/", { replace: true });
    });
    return () => sub.subscription.unsubscribe();
  }, [nav]);

  return <div className="p-6 text-sm text-neutral-500">Signing you in…</div>;
}
