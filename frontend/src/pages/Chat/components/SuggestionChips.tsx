import React from "react";

interface Props {
  suggestions: string[];
  onClick: (content: string) => void;
}

const SuggestionChips: React.FC<Props> = ({ suggestions, onClick }) => {
  if (!suggestions.length) return null;

  return (
    <div className="mt-2 flex flex-wrap gap-2">
      {suggestions.map((text, idx) => (
        <button
          key={`${text}-${idx}`}
          type="button"
          onClick={() => onClick(text)}
          className="rounded-full border border-[#bfd0e6] bg-[#f2f7ff] px-3 py-1 text-xs font-medium text-[#255486] transition hover:border-[#90aed0] hover:bg-[#e8f1ff]"
        >
          {text}
        </button>
      ))}
    </div>
  );
};

export default SuggestionChips;
