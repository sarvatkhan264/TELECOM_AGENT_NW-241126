import os
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from tools import (
    document_search,
    count_allocated,
    count_available,
    count_vlan,
    create_port_status_graph
)


# ==========================================
# 1. Load Environment
# ==========================================

load_dotenv()


# ==========================================
# 2. Create LLM
# ==========================================

groq_api_key = st.secrets.get("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=groq_api_key
)


# ==========================================
# 3. Agent Router
# ==========================================

def route_question(question):

    router_prompt = f"""
You are a Telecom Agent.

Classify the user's question into ONE of
these categories:

DOCUMENT
EXCEL
GRAPH
GENERAL

DOCUMENT:
Questions about telecom knowledge/documentation.

Examples:
What is OLT?
What is FTTH?
What is GPON?
What is VLAN?
How does fiber work?

EXCEL:
Questions asking for calculations or data
from FTTH_RESOURCES.csv.

Examples:
How many allocated ports in PKL36HUF56?
How many available ports in PKL36HUF56?
How many VLANs in PKL36HUF56?

GRAPH:
Questions asking for a graph, chart,
visualization, or comparison of port data.

Examples:
Show allocated and available ports
for PKL36HUF56 as a graph.

Create a graph for PKL36HUF56.

GENERAL:
Greetings or normal conversation.

User Question:
{question}

Return ONLY one word:

DOCUMENT
EXCEL
GRAPH
GENERAL
"""

    response = llm.invoke(
        router_prompt
    )

    return response.content.strip().upper()


# ==========================================
# 4. Extract NODE_OLT_CODE
# ==========================================

def extract_node_olt_code(question):

    extraction_prompt = f"""
You are a Telecom data assistant.

Extract the combined NODE_OLT_CODE
from the user's question.

Examples:

PKL36HUF56
KPF01HUFOO
PHF03HUF56

User Question:
{question}

Return ONLY the combined code.

If no NODE_OLT_CODE is present,
return:

NONE
"""

    response = llm.invoke(
        extraction_prompt
    )

    return response.content.strip().upper()


# ==========================================
# 5. Document Answer
# ==========================================

def document_answer(question):

    documents = document_search(
        question
    )

    if not documents:

        return (
            "No relevant information was "
            "found in the telecom document."
        )

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = f"""
You are a Telecom knowledge assistant.

Answer the question using ONLY the
provided telecom documentation.

If the answer is not present in the
documentation, say:

Information not found in the telecom document.

Documentation:
{context}

Question:
{question}

Give a clear and concise answer.
"""

    response = llm.invoke(
        prompt
    )

    return response.content


# ==========================================
# 6. Excel Answer
# ==========================================

def excel_answer(question):

    node_olt_code = extract_node_olt_code(
        question
    )

    if node_olt_code == "NONE":

        return (
            "Please provide a valid "
            "NODE_OLT_CODE, for example "
            "PKL36HUF56."
        )

    intent_prompt = f"""
Identify the required Excel operation.

Question:
{question}

Possible operations:

COUNT_ALLOCATED
COUNT_AVAILABLE
COUNT_VLAN

Return ONLY one operation.
"""

    response = llm.invoke(
        intent_prompt
    )

    intent = response.content.strip().upper()

    if intent == "COUNT_ALLOCATED":

        result = count_allocated(
            node_olt_code
        )

        return (
            f"OLT {node_olt_code} has "
            f"{result} allocated ports."
        )

    elif intent == "COUNT_AVAILABLE":

        result = count_available(
            node_olt_code
        )

        return (
            f"OLT {node_olt_code} has "
            f"{result} available ports."
        )

    elif intent == "COUNT_VLAN":

        result = count_vlan(
            node_olt_code
        )

        return (
            f"OLT {node_olt_code} has "
            f"{result} unique VLANs."
        )

    else:

        return (
            "I could not determine the "
            "required Excel operation."
        )


# ==========================================
# 7. Graph Answer
# ==========================================

def graph_answer(question):

    node_olt_code = extract_node_olt_code(
        question
    )

    if node_olt_code == "NONE":

        return None, (
            "Please provide a valid "
            "NODE_OLT_CODE, for example "
            "PKL36HUF56."
        )

    fig = create_port_status_graph(
        node_olt_code
    )

    return fig, (
        f"Port status graph for "
        f"{node_olt_code}"
    )


# ==========================================
# 8. Main Agent
# ==========================================

def ask_agent(question):

    route = route_question(
        question
    )

    print("\n==========================================")
    print("AGENT ROUTING")
    print("==========================================")

    print("Question:", question)
    print("Route:", route)

    # --------------------------------------
    # DOCUMENT
    # --------------------------------------

    if route == "DOCUMENT":

        answer = document_answer(
            question
        )

        return route, answer, None


    # --------------------------------------
    # EXCEL
    # --------------------------------------

    elif route == "EXCEL":

        answer = excel_answer(
            question
        )

        return route, answer, None


    # --------------------------------------
    # GRAPH
    # --------------------------------------

    elif route == "GRAPH":

        fig, answer = graph_answer(
            question
        )

        return route, answer, fig


    # --------------------------------------
    # GENERAL
    # --------------------------------------

    elif route == "GENERAL":

        response = llm.invoke(
            question
        )

        return (
            route,
            response.content,
            None
        )


    # --------------------------------------
    # Unknown
    # --------------------------------------

    else:

        return (
            "UNKNOWN",
            "I could not understand the question.",
            None
        )


# ==========================================
# 9. Test Agent
# ==========================================

if __name__ == "__main__":

    question = input(
        "\nAsk your Telecom question: "
    )

    route, answer, fig = ask_agent(
        question
    )

    print("\n==========================================")
    print("FINAL ANSWER")
    print("==========================================")

    print(answer)

    if fig is not None:

        fig.savefig(
            "agent_graph.png"
        )

        print(
            "\nGraph saved as: agent_graph.png"
        )
