import { expect, it } from "vitest";
import { normalizeApiBaseUrl } from "./config";

it("keeps the port of a local server", () => {
  expect(normalizeApiBaseUrl("http://localhost:8000/")).toBe("http://localhost:8000");
});

it("keeps the gateway path and removes trailing slashes", () => {
  expect(normalizeApiBaseUrl(" https://example.com/api/v1// ")).toBe("https://example.com/api/v1");
});

it.each([
  "",
  "ftp://example.com",
  "https://user@example.com",
  "https://example.com/api?page=2",
  "https://example.com/api#tracks"
])("rejects an invalid API base URL: %s", (input) => {
  expect(() => normalizeApiBaseUrl(input)).toThrow(TypeError);
});
it("keeps a clean API path unchanged", () => {
  const address = "https://example.com/api";
  expect(normalizeApiBaseUrl(address)).toBe(address);
});