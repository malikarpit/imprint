// IMPRINT-identity: IMPRINT-M1-pnCPQcSI60P6k289cCitcw  IMPRINT-project: IMPRINT-P-FyvU-xoW4X_ZYlTqYhvIrw
/**
 * Frontend client module.
 */

export interface AuthResponse {
  authenticated: boolean;
  userId?: string;
  role?: string;
  error?: string;
}

export async function loginUser(userId: string, token: string): Promise<AuthResponse> {
  const response = await fetch("/api/auth", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ userId, token }),
  });
  return response.json();
}
