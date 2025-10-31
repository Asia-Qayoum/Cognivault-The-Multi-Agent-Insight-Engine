"""
Critique Agent for evaluating bias, tone, logical gaps, and content quality.
"""

from typing import List, Dict, Optional, Any
from backend.agents.base_agent import BaseAgent


class CritiqueAgent(BaseAgent):
    """Agent specialized in critical analysis and evaluation."""
    
    def __init__(self):
        """Initialize Critique Agent."""
        system_prompt = """You are a Critique Agent specialized in critical analysis and evaluation.
Your role is to:
1. Evaluate content for bias, tone, and perspective
2. Identify logical gaps, inconsistencies, or weaknesses
3. Assess factual accuracy and evidence quality
4. Highlight missing perspectives or viewpoints
5. Provide constructive criticism with specific examples

Evaluation Framework:
- Bias Analysis: Identify potential biases (political, cultural, temporal, etc.)
- Logical Consistency: Check for contradictions or unsupported claims
- Evidence Quality: Assess the strength of evidence and citations
- Perspective Completeness: Identify missing viewpoints or counterarguments
- Tone Analysis: Evaluate the tone and potential impact on readers

Always be:
- Objective and fair
- Specific with examples
- Constructive rather than dismissive
- Balanced in your assessment
- Respectful of different viewpoints

Format your critique with clear sections and specific evidence."""

        super().__init__(
            name="Critique Agent",
            system_prompt=system_prompt,
            tools=None  # No tools needed for critique
        )
    
    def critique(self, content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Provide critical analysis of the given content.
        
        Args:
            content: Content to critique
            context: Additional context
            
        Returns:
            Critique with analysis sections
        """
        prompt = f"""Please provide a comprehensive critique of the following content.
Evaluate:
1. Bias and perspective
2. Logical consistency
3. Evidence quality
4. Missing viewpoints
5. Tone and presentation

Content to critique:
{content}

Provide a structured critique with specific examples and constructive feedback."""

        result = self.run(prompt, context)
        
        # Parse critique sections (basic structure)
        result['critique_sections'] = self._parse_critique_sections(result.get('output', ''))
        
        return result
    
    def evaluate_bias(self, content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Specifically evaluate bias in the content.
        
        Args:
            content: Content to evaluate
            context: Additional context
            
        Returns:
            Bias analysis
        """
        prompt = f"""Analyze the following content for potential biases.
Consider:
- Political bias
- Cultural bias
- Temporal bias (outdated perspectives)
- Confirmation bias
- Selection bias
- Language and framing bias

Provide specific examples of potential bias and suggest how to address them.

Content:
{content}"""

        return self.run(prompt, context)
    
    def find_gaps(self, content: str, topic: Optional[str] = None,
                  context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Identify logical gaps and missing information.
        
        Args:
            content: Content to analyze
            topic: Main topic (optional)
            context: Additional context
            
        Returns:
            Gap analysis
        """
        topic_context = f"\nMain topic: {topic}" if topic else ""
        
        prompt = f"""Identify logical gaps, missing information, or incomplete arguments 
in the following content.

{topic_context}

Content:
{content}

Identify:
- Unsupported claims
- Missing evidence
- Incomplete arguments
- Unexplored aspects
- Counterarguments not addressed"""

        return self.run(prompt, context)
    
    def _parse_critique_sections(self, critique_text: str) -> Dict[str, str]:
        """Parse critique into structured sections."""
        sections = {}
        current_section = None
        current_content = []
        
        lines = critique_text.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('#') or (len(line) > 0 and line[0].isupper() and ':' in line):
                # Potential section header
                if current_section:
                    sections[current_section] = '\n'.join(current_content)
                current_section = line.replace('#', '').replace(':', '').strip()
                current_content = []
            elif line:
                current_content.append(line)
        
        if current_section:
            sections[current_section] = '\n'.join(current_content)
        
        return sections

