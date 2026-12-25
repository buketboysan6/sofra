import { Kullanici } from "../tipler";
export const oturumOku = (): Kullanici | null =>
  JSON.parse(sessionStorage.user || "null");
export async function api<T = void>(
  path: string,
  method = "GET",
  body?: unknown,
  signal?: AbortSignal,
): Promise<T> {
  const token = oturumOku()?.access_token;
  const r = await fetch("/api" + path, {
    method,
    signal,
    headers: {
      ...(token ? { Authorization: "Bearer " + token } : {}),
      ...(body instanceof URLSearchParams
        ? {}
        : { "Content-Type": "application/json" }),
    },
    body: body instanceof URLSearchParams ? body : JSON.stringify(body),
  });
  const data = r.status === 204 ? null : await r.json();
  if (!r.ok) {
    if (r.status === 401 && token) {
      sessionStorage.removeItem("user");
      location.assign("/giris");
    }
    throw Error(r.status + " · " + data.detail);
  }
  return data;
}
