def render_sources_markdown(sources):
    if not sources:
        return "_No sources returned._"
    lines = []
    for i, src in enumerate(sources, start=1):
        meta = src.get("metadata", {})
        source = meta.get("source", "Unknown source")
        location_bits = []
        if meta.get("page"):
            location_bits.append(f"page {meta['page']}")
        if meta.get("sheet"):
            location_bits.append(f"sheet {meta['sheet']}")
        location = ", ".join(location_bits)
        score = src.get("distance")
        score_text = f" | distance={score:.4f}" if isinstance(score, (int, float)) else ""
        lines.append(f"**[{i}] {source}**" + (f" — {location}" if location else "") + score_text)
        preview = src.get("text", "").strip().replace("\n", " ")
        if len(preview) > 500:
            preview = preview[:500] + "..."
        lines.append(f"> {preview}")
    return "\n\n".join(lines)
