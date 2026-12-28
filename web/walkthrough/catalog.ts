import { readSavedReport } from "../src/saved-report";
import { reviewKey } from "../src/review-plan";

// The review plan fingerprint covers the entire shipped report except elapsed
// time. Editorial explanations and line excerpts apply only to this recording.
export const cases = [
  {
    id: "checkout",
    title: "Checkout",
    origin: "Authored example",
    question: "Why review an API test when only pricing changed?",
    explanation:
      "The discount rises from 10% to 15%. For an order of 100, the API test still expects 90. Check whether it should expect 85.",
    note: "No path was found for test_health. An omitted test can still fail.",
    test: "tests/test_api.py::test_create_order",
    change: "shop/pricing.py::discount",
    before: [2],
    after: [2],
    key: "0f719fbd8ec660e46ef5a8cf42c8ba4a796307e25f29263c103bd43888ddbb96",
  },
  {
    id: "feed",
    title: "RSS filter",
    origin: "Open source · loopwerk/django-rss-filter",
    question: "Which existing test calls the edited feed filter?",
    explanation:
      "The filter now checks for missing feed and entry links. The category test still calls it to build the list of articles.",
    note: "test_entry_without_link was added in this change. Check which branches the existing test exercises.",
    test: "tests/test_utils.py::UtilsTest.test_filter_categories",
    change: "rssfilter/utils.py::filter_feed",
    before: [92],
    after: [94, 95],
    key: "e2a47c43c39e7758ca6c52499214e27c3c5c979fff07a08164f0ee49d8a88fd5",
  },
  {
    id: "lookup",
    title: "Static limit",
    origin: "Illustrative example · Dynamic lookup",
    question: "Why is the review queue empty?",
    explanation:
      "The test loads a module by name and looks up the rate with getattr. CodeImpact can’t resolve that call to the edited function.",
    note: "Inspect the module name and the attribute in test_standard_rate before relying on the result.",
    test: undefined,
    change: "rates.py::standard",
    before: [2],
    after: [2],
    key: "a54b10e975a28cfb76d27d40bf3499183134f4155260eee3612b271417506810",
  },
] as const;

export function chooseCase(search: string) {
  const ids = new URLSearchParams(search).getAll("case");
  const match = ids.length === 1 && cases.find((item) => item.id === ids[0]);
  return { example: match || cases[0], unknown: !!ids.length && !match };
}

export async function loadRecording(example: (typeof cases)[number]) {
  const response = await fetch(`./${example.id}.json`, {
    mode: "same-origin",
    redirect: "error",
    credentials: "omit",
  });
  if (!response.ok) throw new Error("Missing recording");
  const report = await readSavedReport(
    new File([await response.blob()], example.id),
  );
  if ((await reviewKey(report)) !== example.key)
    throw new Error("Unexpected recording");
  return report;
}
