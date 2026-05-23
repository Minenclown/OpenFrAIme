"""Markdown to Quill Delta converter."""

import re
from typing import Dict, List, Tuple


def markdown_to_delta(text: str) -> Dict:
    """Convert markdown text to Quill Delta format.
    
    Supports:
    - **bold** or __bold__
    - *italic* or _italic_
    - ~~strikethrough~~
    - `code`
    - [link text](url)
    
    Args:
        text: Markdown-formatted text.
        
    Returns:
        Quill Delta dict with ops array.
    """
    if not text:
        return {"ops": [{"insert": "\n"}]}
    
    # Ensure text ends with newline for proper display
    if not text.endswith("\n"):
        text += "\n"
    
    ops: List[Dict] = []
    
    # Tokenize with regex patterns
    # Order matters: more specific patterns first
    # Pattern groups: (regex, type, group_index_for_content_or_None)
    # For links: group 1 = text, group 2 = url
    
    # Build combined pattern
    patterns = [
        # Links: need special handling
        (r'\[([^\]]+)\]\(([^)]+)\)', 'link', None),
        # Bold: ** or __
        (r'\*\*([^*]+)\*\*', 'bold', 1),
        (r'__([^_]+)__', 'bold', 1),
        # Italic: * or _ (not preceded by same char)
        (r'(?<!\*)\*([^*]+)\*(?!\*)', 'italic', 1),
        (r'(?<!_)_([^_]+)_(?!_)', 'italic', 1),
        # Strikethrough
        (r'~~([^~]+)~~', 'strike', 1),
        # Inline code
        (r'`([^`]+)`', 'code', 1),
    ]
    
    # Combined pattern for finding all tokens
    combined_pattern = r'|'.join([p[0] for p in patterns])
    
    pos = 0
    last_end = 0
    tokens = []
    
    for match in re.finditer(combined_pattern, text):
        # Add plain text before this match
        if match.start() > last_end:
            tokens.append(('text', text[last_end:match.start()]))
        
        # Identify which pattern matched
        matched = False
        for i, (pattern, ptype, _) in enumerate(patterns):
            if re.match(pattern, match.group()):
                tokens.append((ptype, match.group()))
                matched = True
                break
        if not matched:
            tokens.append(('text', match.group()))
        
        last_end = match.end()
    
    # Add remaining text
    if last_end < len(text):
        tokens.append(('text', text[last_end:]))
    
    # Convert tokens to ops
    ops = []
    for ttype, tcontent in tokens:
        if ttype == 'text':
            if tcontent:
                ops.append({"insert": tcontent})
        elif ttype == 'link':
            # Parse link: [text](url)
            m = re.match(r'\[([^\]]+)\]\(([^)]+)\)', tcontent)
            if m:
                ops.append({"insert": m.group(1), "attributes": {"link": m.group(2)}})
        elif ttype == 'bold':
            m = re.match(r'\*\*([^*]+)\*\*|__([^_]+)__', tcontent)
            if m:
                content = m.group(1) if m.group(1) else m.group(2)
                ops.append({"insert": content, "attributes": {"bold": True}})
        elif ttype == 'italic':
            m = re.match(r'(?<!\*)\*([^*]+)\*(?!\*)|(?<!_)_([^_]+)_(?!_)', tcontent)
            if m:
                content = m.group(1) if m.group(1) else m.group(2)
                ops.append({"insert": content, "attributes": {"italic": True}})
        elif ttype == 'strike':
            m = re.match(r'~~([^~]+)~~', tcontent)
            if m:
                ops.append({"insert": m.group(1), "attributes": {"strike": True}})
        elif ttype == 'code':
            m = re.match(r'`([^`]+)`', tcontent)
            if m:
                ops.append({"insert": m.group(1), "attributes": {"code": True}})
    
    if not ops:
        ops = [{"insert": "\n"}]
    
    return {"ops": ops}


def plain_to_delta(text: str) -> Dict:
    """Convert plain text to Quill Delta (no formatting).
    
    Args:
        text: Plain text content.
        
    Returns:
        Quill Delta dict.
    """
    if not text:
        return {"ops": [{"insert": "\n"}]}
    if not text.endswith("\n"):
        text += "\n"
    return {"ops": [{"insert": text}]}
