import boto3
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from pathlib import Path


# ==========================================
# 1. Load FTTH CSV from AWS S3
# ==========================================
@st.cache_data
def load_ftth_data():
    s3 = boto3.client(
        "s3",
        region_name=st.secrets["AWS_DEFAULT_REGION"],
        aws_access_key_id=st.secrets["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=st.secrets["AWS_SECRET_ACCESS_KEY"]
    )

    response = s3.get_object(
        Bucket=st.secrets["S3_BUCKET_NAME"],
        Key="data/FTTH_RESOURCES.csv"
    )

    data = pd.read_csv(
        response["Body"],
        encoding="cp1252",
        low_memory=False
    )

    data.columns = data.columns.str.strip()
    return data


df = load_ftth_data()

# ==========================================
# 3. Create NODE_OLT_CODE
# ==========================================

df["NODE_OLT_CODE"] = (
    df["NODE_CODE"].astype(str).str.strip().str.upper()
    +
    df["OLT_CODE"].astype(str).str.strip().str.upper()
)


# ==========================================
# 4. Load Embedding Model
# ==========================================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ==========================================
# 5. Load Existing Chroma Vector Database
# ==========================================

vector_db = Chroma(
    persist_directory="vectorstore",
    embedding_function=embeddings
)


# ==========================================
# 6. Document Search Tool
# ==========================================

def document_search(question):

    documents = vector_db.similarity_search(
        question,
        k=5
    )

    return documents


# ==========================================
# 7. Filter Data Using NODE_OLT_CODE
# ==========================================

def get_filtered_data(node_olt_code):

    node_olt_code = (
        str(node_olt_code)
        .strip()
        .upper()
    )

    result = df[
        df["NODE_OLT_CODE"]
        .astype(str)
        .str.strip()
        .str.upper()
        == node_olt_code
    ]

    return result


# ==========================================
# 8. Count Allocated Ports
# ==========================================

def count_allocated(node_olt_code):

    result = get_filtered_data(
        node_olt_code
    )

    result = result[
        result["STATUS"]
        .astype(str)
        .str.strip()
        .str.upper()
        == "ALLOCATED"
    ]

    return len(result)


# ==========================================
# 9. Count Available Ports
# ==========================================

def count_available(node_olt_code):

    result = get_filtered_data(
        node_olt_code
    )

    result = result[
        result["STATUS"]
        .astype(str)
        .str.strip()
        .str.upper()
        == "AVAILABLE"
    ]

    return len(result)


# ==========================================
# 10. Count Unique VLANs
# ==========================================

def count_vlan(node_olt_code):

    result = get_filtered_data(
        node_olt_code
    )

    return result["VLAN_NO"].nunique()

# ==========================================
# 11. Create Port Status Graph
# ==========================================

def create_port_status_graph(node_olt_code):

    result = get_filtered_data(
        node_olt_code
    )

    allocated = len(
        result[
            result["STATUS"]
            .astype(str)
            .str.strip()
            .str.upper()
            == "ALLOCATED"
        ]
    )

    available = len(
        result[
            result["STATUS"]
            .astype(str)
            .str.strip()
            .str.upper()
            == "AVAILABLE"
        ]
    )

    statuses = [
        "Allocated",
        "Available"
    ]

    counts = [
        allocated,
        available
    ]

    fig, ax = plt.subplots()

    ax.bar(
        statuses,
        counts
    )

    ax.set_title(
        f"Port Status - {node_olt_code}"
    )

    ax.set_xlabel(
        "Port Status"
    )

    ax.set_ylabel(
        "Number of Ports"
    )

    return fig

    
# ==========================================
# 11. Show Data
# ==========================================

def show_data(node_olt_code):

    result = get_filtered_data(
        node_olt_code
    )

    return result


# ==========================================
# 12. Test Tools
# ==========================================


# ==========================================
# 12. Test Tools
# ==========================================

if __name__ == "__main__":

    node_olt_code = "MOF21HUFLE"

    print("\n==========================================")
    print("TELECOM TOOL TEST")
    print("==========================================")

    print("\nSearching:", node_olt_code)

    # Port Status Graph
    fig = create_port_status_graph(node_olt_code)

    fig.savefig("port_status.png")

    print("\nGraph created successfully!")
    print("Saved as: port_status.png")

    # Filtered Records
    result = get_filtered_data(node_olt_code)

    print("\nTotal records:", len(result))

    # Allocated
    allocated = count_allocated(node_olt_code)
    print("Allocated ports:", allocated)

    # Available
    available = count_available(node_olt_code)
    print("Available ports:", available)

    # VLAN
    vlan = count_vlan(node_olt_code)
    print("Unique VLANs:", vlan)

    # Sample Data
    print("\nSample records:")

    if result.empty:
        print("No records found for", node_olt_code)

    else:
        print(
            result[
                [
                    "NODE_CODE",
                    "OLT_CODE",
                    "NODE_OLT_CODE",
                    "OLT_PORT",
                    "VLAN_NO",
                    "STATUS"
                ]
            ].head(10).to_string(index=False)
        )

    # --------------------------------------
    # Filtered Records
    # --------------------------------------

    result = get_filtered_data(
        node_olt_code
    )

    print(
        "\nTotal records:",
        len(result)
    )


    # --------------------------------------
    # Allocated
    # --------------------------------------

    allocated = count_allocated(
        node_olt_code
    )

    print(
        "Allocated ports:",
        allocated
    )


    # --------------------------------------
    # Available
    # --------------------------------------

    available = count_available(
        node_olt_code
    )

    print(
        "Available ports:",
        available
    )


    # --------------------------------------
    # VLAN
    # --------------------------------------

    vlan = count_vlan(
        node_olt_code
    )

    print(
        "Unique VLANs:",
        vlan
    )


    # --------------------------------------
    # Sample Data
    # --------------------------------------

    print("\nSample records:")

    if result.empty:

        print(
            "No records found for",
            node_olt_code
        )

    else:

        print(
            result[
                [
                    "NODE_CODE",
                    "OLT_CODE",
                    "NODE_OLT_CODE",
                    "OLT_PORT",
                    "VLAN_NO",
                    "STATUS"
                ]
            ].head(10).to_string(index=False)
        )
