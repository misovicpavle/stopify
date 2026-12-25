export function normalizeApiBaseUrl(input: string): string {
  const url = new URL(input.trim());

  if (url.protocol !== "http:" && url.protocol !== "https:") {
    throw new TypeError("The API base URL must use HTTP or HTTPS.");
  }

  if (url.username || url.password || url.search || url.hash) {
    throw new TypeError("The API base URL cannot contain credentials, a query or a fragment.");
  }

  return url.origin + url.pathname.replace(/\/+$/, "");
}
