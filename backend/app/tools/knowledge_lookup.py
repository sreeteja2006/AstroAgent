import os
from pathlib import Path

def knowledge_lookup(query: str):
    base_dir = Path(os.path.dirname(os.path.dirname(__file__)))
    knowledge_file = base_dir / "knowledge" / "astrology_notes.md"

    if not knowledge_file.exists():
        return {"success": False, "error": "Knowledge file not found", "data": None}

    text = knowledge_file.read_text()
    sections = text.split("\n# ")
    
    query_words = set(query.lower().split())
    matches = []

    for section in sections:
        section_content = section.strip()
        if not section_content: continue
        
        # Add '#' back if it was split
        full_section = "# " + section_content if not section_content.startswith("#") else section_content
        
        section_lower = full_section.lower()
        # Count matches for relevance
        match_count = sum(1 for word in query_words if word in section_lower)
        
        if match_count > 0:
            matches.append((match_count, full_section))

    # Sort by number of word matches (descending)
    matches.sort(key=lambda x: x[0], reverse=True)

    return {
        "success": True,
        "error": None,
        "data": {
            "query": query,
            "matches": [m[1] for m in matches[:5]]
        }
    }
