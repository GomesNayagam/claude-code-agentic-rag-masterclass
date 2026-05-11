import type { Thread } from "../../lib/api";

type Props = {
  threads: Thread[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
};

export default function ThreadList({ threads, activeId, onSelect, onNew }: Props) {
  return (
    <aside className="flex h-full w-64 flex-col border-r border-neutral-200 bg-white">
      <div className="p-3">
        <button
          onClick={onNew}
          className="w-full rounded-md bg-neutral-900 px-3 py-2 text-sm font-medium text-white hover:bg-neutral-800"
        >
          + New chat
        </button>
      </div>
      <div className="flex-1 overflow-y-auto px-2 pb-3">
        {threads.length === 0 && (
          <p className="px-2 text-xs text-neutral-500">No threads yet.</p>
        )}
        {threads.map((t) => (
          <button
            key={t.id}
            onClick={() => onSelect(t.id)}
            className={`mb-1 block w-full truncate rounded-md px-2 py-1.5 text-left text-sm ${
              activeId === t.id ? "bg-neutral-100 font-medium" : "hover:bg-neutral-50"
            }`}
          >
            {t.title || "Untitled"}
          </button>
        ))}
      </div>
    </aside>
  );
}
