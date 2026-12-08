"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { api } from "@/shared/api/client";

type Doc = { id: number; filename: string; status: string };

// A colour for each status badge
const colors: Record<string, string> = {
  queued: "bg-yellow-500/20 text-yellow-300",
  parsing: "bg-blue-500/20 text-blue-300 animate-pulse",
  ready: "bg-emerald-500/20 text-emerald-300",
  failed: "bg-red-500/20 text-red-300",
};

export default function LibraryPage() {
  const queryClient = useQueryClient();
  const [dragging, setDragging] = useState(false);
  const [confirmingId, setConfirmingId] = useState<number | null>(null);

  // Load the documents; keep refreshing every 2 seconds while any is still processing
  const { data: docs, isLoading, error: documentsError } = useQuery<Doc[]>({
    queryKey: ["documents"],
    queryFn: () => api("/api/library/documents"),
    refetchInterval: (query) =>
      query.state.data?.some((d) => d.status === "queued" || d.status === "parsing") ? 2000 : false,
  });

  // Upload one file as form data (the backend field is called "file"), then refresh the list
  const upload = useMutation({
    mutationFn: (file: File) => {
      const form = new FormData();
      form.append("file", file);
      return api("/api/library/upload", { method: "POST", body: form });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["documents"] }),
  });

  const remove = useMutation({
    mutationFn: (documentId: number) =>
      api(`/api/library/documents/${documentId}`, { method: "DELETE" }),
    onSuccess: (_result, documentId) => {
      queryClient.removeQueries({ queryKey: ["page", documentId] });
      setConfirmingId(null);
    },
    onSettled: () => queryClient.invalidateQueries({ queryKey: ["documents"] }),
  });

  // Start the upload for the first picked or dropped file
  function pick(files: FileList | null) {
    if (files?.[0]) upload.mutate(files[0]);
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
        Library
      </h1>

      {/* Drop area: glows while a file is dragged over it */}
      <label
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files); }}
        className={`flex cursor-pointer flex-col items-center rounded-2xl border-2 border-dashed p-10 text-center transition ${
          dragging
            ? "scale-105 border-fuchsia-400 bg-fuchsia-500/10 shadow-[0_0_40px_rgba(217,70,239,0.5)]"
            : "border-indigo-500/40 bg-white/5 hover:border-indigo-400 hover:shadow-[0_0_30px_rgba(99,102,241,0.4)]"
        }`}
      >
        <p className="text-lg">Drop a PDF here or click to choose one</p>
        <input
          type="file"
          accept=".pdf"
          className="hidden"
          onChange={(e) => { pick(e.target.files); e.target.value = ""; }}
        />
      </label>

      {/* Moving bar while uploading, red message if the upload fails */}
      {upload.isPending && (
        <div className="h-2 overflow-hidden rounded-full bg-white/10">
          <div className="h-full w-1/2 animate-pulse rounded-full bg-gradient-to-r from-indigo-500 to-fuchsia-500" />
        </div>
      )}
      {upload.error && <p className="text-sm text-red-400">{upload.error.message}</p>}
      {remove.error && <p className="text-sm text-red-400" role="alert">{remove.error.message}</p>}
      {documentsError && <p className="text-sm text-red-400" role="alert">{documentsError.message}</p>}

      {/* Skeleton while loading, empty state when there are no documents */}
      {isLoading && [1, 2, 3].map((n) => <div key={n} className="h-14 animate-pulse rounded-xl bg-white/10" />)}
      {docs?.length === 0 && <p className="text-center text-slate-400">No documents yet. Upload your first PDF above.</p>}

      {/* The document list; each row fades in a little after the previous one */}
      {docs?.map((d, i) => (
        <article
          aria-label={d.filename}
          key={d.id}
          style={{ animationDelay: `${i * 80}ms` }}
          className="fade-up rounded-xl border border-white/10 bg-white/5 px-5 py-4 transition hover:border-indigo-400/50 hover:shadow-[0_0_25px_rgba(99,102,241,0.3)]"
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="min-w-0 flex-1 break-all">{d.filename}</span>
            <div className="flex items-center gap-3">
              <span className={`rounded-full px-3 py-1 text-xs ${colors[d.status] ?? ""}`}>{d.status}</span>
              <button
                aria-label={`Delete ${d.filename}`}
                className="rounded-lg border border-red-400/20 px-3 py-1.5 text-xs text-red-300 transition hover:border-red-400/50 hover:bg-red-500/10 disabled:cursor-wait disabled:opacity-50"
                disabled={remove.isPending}
                onClick={() => {
                  remove.reset();
                  setConfirmingId(d.id);
                }}
                type="button"
              >
                Delete
              </button>
            </div>
          </div>

          {confirmingId === d.id && (
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4">
              <p className="text-sm text-slate-300">Delete this PDF and its indexed notes? This action cannot be undone.</p>
              <div className="flex gap-2">
                <button
                  className="rounded-lg px-3 py-2 text-xs text-slate-300 transition hover:bg-white/10 disabled:opacity-50"
                  disabled={remove.isPending}
                  onClick={() => setConfirmingId(null)}
                  type="button"
                >
                  Cancel
                </button>
                <button
                  className="rounded-lg bg-red-500/80 px-3 py-2 text-xs font-medium text-white transition hover:bg-red-500 disabled:cursor-wait disabled:opacity-50"
                  disabled={remove.isPending}
                  onClick={() => remove.mutate(d.id)}
                  type="button"
                >
                  {remove.isPending ? "Deleting..." : "Confirm delete"}
                </button>
              </div>
            </div>
          )}
        </article>
      ))}
    </div>
  );
}