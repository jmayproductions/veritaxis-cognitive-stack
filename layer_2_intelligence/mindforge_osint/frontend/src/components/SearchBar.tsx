import { FormEvent, useMemo, useState } from "react";
import { useReactFlow } from "reactflow";
import { useOSINTGraphStore } from "../hooks/useGraphStore";

const SearchBar = () => {
  const [query, setQuery] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const { nodes } = useOSINTGraphStore();
  const reactFlow = useReactFlow();

  const matches = useMemo(() => {
    if (!query.trim()) {
      return [];
    }
    const lower = query.toLowerCase();
    return nodes.filter((node) => {
      const title = (node.data?.title as string | undefined)?.toLowerCase() || "";
      const description = (node.data?.description as string | undefined)?.toLowerCase() || "";
      const tags = (node.data?.tags as string[] | undefined) || [];
      const tagMatch = tags.some(tag => tag.toLowerCase().includes(lower));
      
      return title.includes(lower) || description.includes(lower) || tagMatch;
    });
  }, [nodes, query]);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (matches.length > 0) {
      const node = matches[0];
      reactFlow.setCenter(node.position.x, node.position.y, {
        zoom: 1.4,
        duration: 500
      });
      setIsOpen(false);
      setQuery("");
    }
  };

  const handleNodeSelect = (node: any) => {
    reactFlow.setCenter(node.position.x, node.position.y, {
      zoom: 1.4,
      duration: 500
    });
    setIsOpen(false);
    setQuery("");
  };

  return (
    <div className="relative">
      <form onSubmit={handleSubmit}>
        <div className="relative">
          <input
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              setIsOpen(true);
            }}
            onFocus={() => setIsOpen(true)}
            onBlur={() => setTimeout(() => setIsOpen(false), 200)}
            placeholder="🔍 Search nodes, tags..."
            className="w-64 rounded-lg border border-white/20 bg-white/10 backdrop-blur-sm px-4 py-2 text-sm text-white placeholder:text-white/60 focus:border-white/40 focus:outline-none focus:ring-2 focus:ring-white/20"
          />
          {query && (
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setIsOpen(false);
              }}
              className="absolute right-2 top-1/2 -translate-y-1/2 text-white/60 hover:text-white"
            >
              ✕
            </button>
          )}
        </div>
      </form>
      
      {isOpen && matches.length > 0 && (
        <div className="absolute right-0 top-full z-30 mt-1 max-h-64 w-80 overflow-y-auto rounded-lg border border-white/20 bg-slate-900/95 shadow-xl backdrop-blur">
          <div className="p-2">
            <div className="text-xs text-slate-400 mb-2">
              Found {matches.length} result{matches.length !== 1 ? 's' : ''}
            </div>
            {matches.map((match) => (
              <button
                key={match.id}
                type="button"
                onMouseDown={(event) => event.preventDefault()}
                onClick={() => handleNodeSelect(match)}
                className="flex w-full flex-col items-start gap-1 px-3 py-2 text-left text-sm text-white hover:bg-white/10 rounded-md transition-colors"
              >
                <div className="flex items-center gap-2 w-full">
                  <span className="font-medium truncate">
                    {match.data?.title || "Untitled Event"}
                  </span>
                  {match.data?.confidence !== undefined && (
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      match.data.confidence > 0.7 
                        ? 'bg-green-500/20 text-green-300' 
                        : match.data.confidence > 0.4 
                        ? 'bg-yellow-500/20 text-yellow-300'
                        : 'bg-red-500/20 text-red-300'
                    }`}>
                      {Math.round(match.data.confidence * 100)}%
                    </span>
                  )}
                </div>
                {match.data?.description && (
                  <span className="text-xs text-slate-400 truncate w-full">
                    {match.data.description}
                  </span>
                )}
                {match.data?.tags && match.data.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-1">
                    {(match.data.tags as string[]).slice(0, 3).map((tag, index) => (
                      <span key={index} className="text-xs bg-blue-500/20 text-blue-300 px-2 py-0.5 rounded">
                        #{tag}
                      </span>
                    ))}
                    {(match.data.tags as string[]).length > 3 && (
                      <span className="text-xs text-slate-500">
                        +{(match.data.tags as string[]).length - 3} more
                      </span>
                    )}
                  </div>
                )}
              </button>
            ))}
          </div>
        </div>
      )}
      
      {isOpen && query.trim() && matches.length === 0 && (
        <div className="absolute right-0 top-full z-30 mt-1 w-80 rounded-lg border border-white/20 bg-slate-900/95 shadow-xl backdrop-blur">
          <div className="p-4 text-center text-sm text-slate-400">
            No results found for "{query}"
          </div>
        </div>
      )}
    </div>
  );
};

export default SearchBar;