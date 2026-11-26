const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...init?.headers,
    },
    cache: "no-store",
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof body.detail === "string" ? body.detail : `Request failed (${response.status})`;
    throw new Error(message);
  }
  return body as T;
}

export const currency = (value: number, code = "LKR") => {
  if (code === "LKR") return `Rs. ${new Intl.NumberFormat("en-LK", { maximumFractionDigits: 0 }).format(value)}`;
  return new Intl.NumberFormat("en-LK", { style: "currency", currency: code, maximumFractionDigits: 0 }).format(value);
};
