# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import uuid
from datetime import datetime
from langchain.document_loaders import DirectoryLoader
from langchain_community.vectorstores import FAISS


# Dynamically generate a collection name
def generate_collection_name(base_name="documents"):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return f"{base_name}_{timestamp}_{uuid.uuid4().hex[:6]}"


# Example usage
collection_name = generate_collection_name("github_papers")
print(collection_name)  # Output: "github_papers_2023-10-01_12-34-56_a1b2c3"
