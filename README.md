# TechDraw

TechDraw is a technical drawing analyzer that uses AI to extract information from technical drawings, blueprints, and engineering diagrams.

## Installation

```bash
poetry install
```

## Basic Usage

### Simple Queries

For straightforward questions on technical drawings, you can use TechDraw directly:

```python
from techdraw.agent import TechDraw

# Initialize the agent
agent = TechDraw()

# Analyze a technical drawing
response = agent.invoke(
    query="What is the dimension of part A?",
    attached="path/to/your/drawing.pdf"  # can be file path or image array
)

print(response.text)
```

## Advanced Usage: Step-by-Step Analysis for Complex Drawings

For large or complex technical drawings where the relevant information might be in a small region, TechDraw supports a two-step approach:

1. **Zooming Step**: First, identify the most relevant region
2. **Analysis Step**: Then, analyze the cropped region for detailed information

### Step 1: Region Identification

Use the zooming prompt to identify the relevant bounding box:

```python
# Define your query and file path
PATH = "path/to/your/drawing.pdf"
QUERY = "Your specific question about the drawing"

# Define the zooming prompt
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

# Get the bounding box (you can pass either the PDF path or the image array)
response = agent.invoke(
    query=ZOOMING_PROMPT.format(query=QUERY),
    attached=PATH,  # or attached=img for image array
)

# Parse the coordinates
raw_bboxes = response.text.split(",")
xmin, ymin, xmax, ymax = map(int, raw_bboxes)
print(f"Identified bounding box: xmin={xmin}, ymin={ymin}, xmax={xmax}, ymax={ymax}")
```

### Step 2: Analyze with Coordinates

Use the identified coordinates to focus the analysis on the relevant region:

```python
# The agent will use the coordinates internally for focused analysis
RESPONSE_PROMPT = """
You are a technical drawing analyst. Your task is to respond precisely to the user's question based on the provided technical drawing segment.
Only respond with the specific information requested, avoiding any additional commentary or unrelated details.
USER QUESTION: {query}
"""

# Get the final answer using the coordinates for focused analysis
response = agent.invoke(
    query=f"{RESPONSE_PROMPT.format(query=QUERY)}\n\nFocus on region: xmin={xmin}, ymin={ymin}, xmax={xmax}, ymax={ymax}",
    attached=PATH,
)

print(response.text)
```

## When to Use Each Approach

- **Simple Approach**: Use for straightforward questions on small to medium-sized drawings
- **Step-by-Step Approach**: Use for:
  - Large, complex technical drawings
  - Detailed questions about specific components
  - When you need to focus on a particular region
  - CAD drawings with multiple views or detailed sections

## Features

- Support for PDF technical drawings
- Intelligent region detection for complex drawings
- Coordinate-based region focusing
- AI-powered technical drawing interpretation
- Flexible input: accepts both file paths and image arrays as `attached` parameter

## Requirements

- Python 3.8+
- TechDraw agent dependencies

## Tips

- Be specific in your questions for more accurate results
- The zooming approach works best when you can clearly describe what information you're looking for
- The agent will automatically handle image processing and region focusing based on the provided coordinates