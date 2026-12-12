import { useState, type FormEvent } from "react";
import type { AuditRequest, SampleCase } from "../types/audit";

const FLAWED_EXAMPLE: AuditRequest = {
  title: "Maximum Pair Product",
  statement:
    "Given an array of N integers, find the maximum possible product of two distinct elements in the array.",
  input_format:
    "The first line contains an integer N. The second line contains N space-separated integers A_1, A_2, ..., A_N.",
  output_format:
    "Output a single integer representing the maximum product of two distinct elements.",
  constraints: "1 <= N <= 200000\n-10^9 <= A_i <= 10^9",
  samples: [
    { input: "4\n1 5 2 3", output: "15" },
    { input: "5\n-10 -20 1 2 3", output: "200" },
  ],
  intended_algorithm: "Brute force nested loops checking all pairs (i, j) with i < j",
  expected_time_complexity: "O(N^2)",
  expected_space_complexity: "O(N)",
  reference_implementation:
    "int ans = 0;\nfor (int i = 0; i < n; i++) {\n    for (int j = i + 1; j < n; j++) {\n        if (a[i] * a[j] > ans) ans = a[i] * a[j];\n    }\n}",
  editorial:
    "Iterate over all pairs of indices (i, j) with i < j and compute A[i] * A[j]. Return the maximum value found.",
  time_limit_seconds: 1.0,
  memory_limit_mb: 256,
};

const EMPTY_FORM: AuditRequest = {
  title: "",
  statement: "",
  input_format: "",
  output_format: "",
  constraints: "",
  samples: [{ input: "", output: "" }],
  intended_algorithm: "",
  expected_time_complexity: "",
  expected_space_complexity: "",
  time_limit_seconds: 1.0,
  memory_limit_mb: 256,
};

interface Props {
  loading: boolean;
  onSubmit: (payload: AuditRequest) => void;
}

export function ProblemInputForm({ loading, onSubmit }: Props) {
  const [form, setForm] = useState<AuditRequest>(EMPTY_FORM);

  const update = <K extends keyof AuditRequest>(
    key: K,
    value: AuditRequest[K]
  ) => setForm((previous) => ({ ...previous, [key]: value }));

  const updateSample = (
    index: number,
    field: keyof SampleCase,
    value: string
  ) => {
    const next = form.samples.map((sample, sampleIndex) =>
      sampleIndex === index ? { ...sample, [field]: value } : sample
    );
    update("samples", next);
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit({
      ...form,
      reference_implementation:
        form.reference_implementation?.trim() || null,
      editorial: form.editorial?.trim() || null,
    });
  };

  const inputCls =
    "w-full border border-slate-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500";

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-5 bg-white border border-slate-200 rounded-lg p-6 shadow-sm"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b pb-3">
        <h2 className="text-lg font-semibold">Submit CP Problem for Audit</h2>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setForm(FLAWED_EXAMPLE)}
            className="text-xs bg-amber-100 text-amber-900 px-3 py-1.5 rounded font-medium hover:bg-amber-200"
          >
            Load Flawed Example
          </button>
          <button
            type="button"
            onClick={() => setForm(EMPTY_FORM)}
            className="text-xs bg-slate-100 text-slate-700 px-3 py-1.5 rounded hover:bg-slate-200"
          >
            Clear
          </button>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Problem Title *</label>
        <input
          required
          className={inputCls}
          value={form.title}
          onChange={(event) => update("title", event.target.value)}
          placeholder="e.g., Maximum Pair Product"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Problem Statement *
        </label>
        <textarea
          required
          rows={4}
          className={inputCls}
          value={form.statement}
          onChange={(event) => update("statement", event.target.value)}
        />
      </div>

      <div className="grid sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">
            Input Format *
          </label>
          <textarea
            required
            rows={3}
            className={inputCls}
            value={form.input_format}
            onChange={(event) => update("input_format", event.target.value)}
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">
            Output Format *
          </label>
          <textarea
            required
            rows={3}
            className={inputCls}
            value={form.output_format}
            onChange={(event) => update("output_format", event.target.value)}
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Constraints *</label>
        <textarea
          required
          rows={2}
          className={`${inputCls} font-mono`}
          value={form.constraints}
          onChange={(event) => update("constraints", event.target.value)}
          placeholder="1 <= N <= 200000"
        />
      </div>

      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <label className="text-sm font-medium">Sample Cases *</label>
          <button
            type="button"
            onClick={() =>
              update("samples", [...form.samples, { input: "", output: "" }])
            }
            className="text-xs text-indigo-600 font-medium hover:underline"
          >
            + Add Sample
          </button>
        </div>
        {form.samples.map((sample, index) => (
          <div
            key={index}
            className="grid sm:grid-cols-2 gap-3 bg-slate-50 p-3 rounded border border-slate-200"
          >
            <textarea
              required
              rows={2}
              className={`${inputCls} font-mono`}
              placeholder={`Sample ${index + 1} Input`}
              value={sample.input}
              onChange={(event) =>
                updateSample(index, "input", event.target.value)
              }
            />
            <div className="flex gap-2">
              <textarea
                required
                rows={2}
                className={`${inputCls} font-mono`}
                placeholder={`Sample ${index + 1} Output`}
                value={sample.output}
                onChange={(event) =>
                  updateSample(index, "output", event.target.value)
                }
              />
              {form.samples.length > 1 && (
                <button
                  type="button"
                  onClick={() =>
                    update(
                      "samples",
                      form.samples.filter((_, sampleIndex) => sampleIndex !== index)
                    )
                  }
                  className="text-xs text-red-600 px-2"
                  aria-label={`Remove sample ${index + 1}`}
                >
                  ✕
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="grid sm:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">
            Intended Algorithm *
          </label>
          <input
            required
            className={inputCls}
            value={form.intended_algorithm}
            onChange={(event) => update("intended_algorithm", event.target.value)}
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">
            Expected Time Complexity *
          </label>
          <input
            required
            className={`${inputCls} font-mono`}
            value={form.expected_time_complexity}
            onChange={(event) =>
              update("expected_time_complexity", event.target.value)
            }
            placeholder="O(N log N)"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">
            Expected Space Complexity *
          </label>
          <input
            required
            className={`${inputCls} font-mono`}
            value={form.expected_space_complexity}
            onChange={(event) =>
              update("expected_space_complexity", event.target.value)
            }
            placeholder="O(N)"
          />
        </div>
      </div>

      <div className="grid sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">
            Time Limit (seconds)
          </label>
          <input
            type="number"
            step="0.1"
            min="0.1"
            className={inputCls}
            value={form.time_limit_seconds ?? 1.0}
            onChange={(event) =>
              update("time_limit_seconds", Number(event.target.value))
            }
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">
            Memory Limit (MB)
          </label>
          <input
            type="number"
            min="16"
            className={inputCls}
            value={form.memory_limit_mb ?? 256}
            onChange={(event) =>
              update("memory_limit_mb", Number(event.target.value))
            }
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Reference Implementation (Optional)
        </label>
        <textarea
          rows={3}
          className={`${inputCls} font-mono`}
          value={form.reference_implementation ?? ""}
          onChange={(event) =>
            update("reference_implementation", event.target.value)
          }
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Editorial (Optional)
        </label>
        <textarea
          rows={3}
          className={inputCls}
          value={form.editorial ?? ""}
          onChange={(event) => update("editorial", event.target.value)}
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full sm:w-auto bg-indigo-600 text-white px-6 py-2.5 rounded-md font-medium hover:bg-indigo-700 disabled:opacity-50"
      >
        {loading ? "Running Static + AI Audit..." : "Run Audit"}
      </button>
    </form>
  );
}
