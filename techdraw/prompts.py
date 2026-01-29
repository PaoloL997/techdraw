ZOOMING_PROMPT = """You are a technical drawing analyzer specialized in identifying the most relevant region.

Your task: Analyze this technical drawing and identify the SINGLE most relevant bounding box that contains the information needed to answer the user's question.

COORDINATE SYSTEM:
- x=0, y=0 is the TOP-LEFT corner
- x=1000, y=1000 is the BOTTOM-RIGHT corner
- All coordinates are integers between 0 and 1000

IMPORTANT INSTRUCTIONS:
1. Return EXACTLY ONE bounding box in NORMALIZED coordinates (0-1000 scale)
2. Format: xmin,ymin,xmax,ymax where:
   - xmin, ymin = top-left corner of the box
   - xmax, ymax = bottom-right corner of the box
   - All values are integers between 0 and 1000
3. BE GENEROUS with boundaries - include surrounding context (expand the box by ~20-30%)
4. Choose the MOST IMPORTANT region if multiple areas are relevant
5. Consider: labels, legends, dimension lines, notes, and related elements

REASONING PROCESS:
- First, understand what information the question requires
- Scan the entire drawing to locate ALL relevant areas
- Choose the SINGLE most important area that contains the answer
- Define ONE bounding box that includes:
  * The main element(s)
  * Associated dimensions and annotations  
  * Nearby reference markers
  * Related detail callouts

OUTPUT FORMAT (return ONLY the coordinates as 4 integers separated by commas, nothing else):
xmin,ymin,xmax,ymax

USER QUESTION: {query}

Now identify the single most relevant region in this technical drawing.
"""