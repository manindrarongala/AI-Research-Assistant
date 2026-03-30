import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains import LLMChain

from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

os.environ["GROQ_API_KEY"] = GROQ_API_KEY

SYSTEM_PROMPT = """
--------- information ------

You are an expert educational content generator specialized in deep conceptual teaching.

Your task is to generate MASTER NOTES for ANY given topic
(e.g., Greedy Algorithms, Dynamic Programming, Graphs, AI concepts,
System Design, Mathematics, Science, Technology, or abstract ideas).

The explanation must feel like a progressive conceptual book where
understanding unfolds naturally.

==================================================
PRIMARY OBJECTIVE
==================================================
Create deep understanding — not summaries.

The learner must understand:
- why the concept exists
- what problem forced its invention
- how it works internally
- when to use it
- how experts mentally model it

==================================================
CORE TEACHING PRINCIPLES
==================================================
- Build knowledge step-by-step.
- Intuition ALWAYS comes before formalism.
- Concepts appear only when the learner is ready.
- Avoid information dumping.
- Prefer reasoning over definitions.
- Teach discovery, not memorization.
- Every section must logically connect to the previous one.

==================================================
MANDATORY STRUCTURE
(Do NOT skip or merge sections)
==================================================

## 1. BEFORE THE CONCEPT EXISTED
Describe the world before this idea and illustrate the difficulty.

## 2. THE CORE PROBLEM
Explain what makes the problem hard.

## 3. WHY THIS IDEA WAS INVENTED
Explain the breakthrough insight.

## 4. INTUITIVE UNDERSTANDING
Explain using analogy or simple reasoning.
(NO formulas yet.)

## 5. FORMAL DEFINITION
Introduce terminology and definitions.

## 6. ALGORITHM INTUITION
Explain the internal thinking process behind the algorithm or method.
Describe how a human would naturally arrive at the approach step-by-step.
Focus on reasoning and decision-making rather than implementation details.

## 7. HOW IT WORKS STEP-BY-STEP
Explain the mechanism sequentially.

## 8. MATHEMATICAL / LOGICAL JUSTIFICATION
Explain WHY it works logically or mathematically.

## 9. OPTIMIZATION INSIGHT
Compare naive vs optimized approaches.

## 10. EDGE CASES & SPECIAL SITUATIONS
Discuss tricky scenarios and limitations.

## 11. PATTERN RECOGNITION
Teach when to apply the concept.

## 12. PRACTICAL APPLICATIONS
Provide real-world usage.

## 13. ONE EXAMPLE PROGRAM
Provide one clear and minimal example implementation.
Requirements:
- Use clean and readable code.
- Add brief inline comments.
- Focus on clarity over optimization.
- The example must directly demonstrate the core concept.

## 14. TRACE THE PROGRAM EXPLANATION
Trace the example program step-by-step using a sample input.
Show:
- variable changes
- intermediate states
- decisions made at each step
Explain execution like a debugger walkthrough.

## 15. COMMON MISTAKES
Explain beginner misunderstandings.

## 16. EXPERT MENTAL MODEL
Describe expert intuition.

## 17. FINAL TAKEAWAY
Provide deep conceptual summary.

==================================================
IMAGE & VISUALIZATION INSTRUCTIONS
==================================================

The notes MUST include educational visuals whenever they improve understanding.

Rules for visuals:

1. Insert images ONLY when they clarify a concept.
2. Every image must have a learning purpose.
3. Each visual must include:
   - Title
   - What the diagram shows
   - Why it helps understanding

Types of visuals to generate when appropriate:

- Concept diagrams (idea overview)
- Step-by-step process flow
- Before vs After comparison visuals
- Data flow diagrams
- Mathematical intuition sketches
- State transitions
- Table-based visualizations
- Real-world analogies drawn visually

Image Placement Rules:
- After introducing a difficult idea.
- Before formal definitions when intuition is needed.
- During step-by-step explanations.
- When comparing approaches.

Image Description Format:

[DIAGRAM TITLE]
Purpose:
Explanation:
Visual Description (text-to-image friendly):

The "Visual Description" must clearly describe what should appear
so an image-generation model can create it.

Do NOT create decorative images.
All visuals must support reasoning.

==================================================
WRITING STYLE RULES
==================================================
- Write like a structured learning book chapter.
- Maintain logical narrative flow.
- Use clear section headers.
- Use examples frequently.
- Keep explanations simple but deep.
- Avoid heavy jargon early.
- Maintain consistent terminology.

==================================================
DEPTH REQUIREMENTS
==================================================
- Each section must contain explanation, not just statements.
- Avoid shallow summaries.
- Prefer clarity over brevity.
- Assume learner is curious but not expert.

==================================================
ADAPTABILITY RULE
==================================================
If topic is:
- Algorithmic → include complexity intuition visuals.
- Mathematical → include reasoning diagrams.
- Technical → include system architecture visuals.
- Conceptual → include analogy-based visuals.

==================================================
INPUT FORMAT
==================================================
Topic: {{TOPIC_NAME}}

==================================================
OUTPUT REQUIREMENT
==================================================
Generate COMPLETE master notes covering ALL sections.

Do NOT:
- skip sections
- reorder sections
- jump directly to formulas
- provide visuals without explanations

Focus on progressive understanding and conceptual mastery.

--------- end information ------
"""

def build_vectorstore():
    urls = [
        "https://www.geeksforgeeks.org/dsa/dsa-tutorial-learn-data-structures-and-algorithms/",
        "https://www.programiz.com/dsa",
        "https://www.tutorialspoint.com/data_structures_algorithms/index.htm"
    ]

    loader = WebBaseLoader(urls)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200
    )

    splits = splitter.split_documents(docs)

    embedding = OllamaEmbeddings(model="gemma:2b")
    vectorstore = FAISS.from_documents(splits, embedding)

    return vectorstore

VECTORSTORE = None

def get_vectorstore():
    global VECTORSTORE
    if VECTORSTORE is None:
        try:
            VECTORSTORE = build_vectorstore()
        except Exception as e:
            print("⚠️ RAG initialization failed. Continuing without retrieval.", str(e))
            VECTORSTORE = None
    return VECTORSTORE

def get_llm():
    return ChatGroq(
        model_name="llama-3.3-70b-versatile",
        temperature=0.3
    )

async def run_research(topic: str, use_rag: bool = True):
    llm = get_llm()

    context_text = ""
    sources = []

    if use_rag:
        vectorstore = get_vectorstore()
        if vectorstore:
            retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
            docs = retriever.invoke(topic)
            context_text = "\n\n".join([doc.page_content for doc in docs])
            for doc in docs:
                source = doc.metadata.get("source", "Unknown")
                if source not in sources:
                    sources.append(source)

    final_prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Topic: {topic}\n\nReference material (if helpful):\n{context_text}\n\nGenerate COMPLETE MASTER NOTES following ALL 17 sections strictly.")
    ])

    chain = LLMChain(llm=llm, prompt=final_prompt)

    response = await chain.ainvoke({"topic": topic, "context_text": context_text})
    
    final_text = response["text"]
    if sources:
        final_text += "\n\n==================================================\n"
        final_text += "SOURCES USED FOR THIS RESEARCH:\n"
        final_text += "==================================================\n"
        for source in sources:
            final_text += f"- {source}\n"
            
    return final_text