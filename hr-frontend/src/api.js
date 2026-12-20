import { useEffect, useState } from "react";

// Vide en développement (proxy Vite). En production : VITE_API_URL=https://votre-api
const BASE = import.meta.env.VITE_API_URL ?? "";

function readError(status, body) {
  if (body && typeof body.detail === "string") return body.detail;
  return `Erreur ${status}`;
}

export async function apiPost(path, payload) {
  const res = await fetch(BASE + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(
      res.status === 422
        ? "Certaines valeurs sont invalides. Vérifiez les champs du formulaire."
        : readError(res.status, body)
    );
  }
  return body;
}

// Charge une route GET et renvoie { data, error, loading }
export function useApi(path) {
  const [state, setState] = useState({ data: null, error: null, loading: true });

  useEffect(() => {
    let cancelled = false;
    setState((s) => ({ ...s, loading: true }));
    fetch(BASE + path)
      .then(async (res) => {
        const body = await res.json().catch(() => null);
        if (!res.ok) throw new Error(readError(res.status, body));
        return body;
      })
      .then((data) => !cancelled && setState({ data, error: null, loading: false }))
      .catch((e) => {
        if (cancelled) return;
        const msg =
          e instanceof TypeError
            ? "API injoignable. Lancez hr-api : python -m uvicorn main:app --reload --port 8000"
            : e.message;
        setState({ data: null, error: msg, loading: false });
      });
    return () => {
      cancelled = true;
    };
  }, [path]);

  return state;
}

export const nf = new Intl.NumberFormat("fr-FR");
export const pct = (v) => `${(v * 100).toFixed(1).replace(".", ",")} %`;
