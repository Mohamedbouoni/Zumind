# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import hashlib
import os
import uuid
from datetime import datetime


class AIHelper:
    @staticmethod
    # Dynamically generate a collection name
    def generate_collection_name(base_name="documents"):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        return f"{base_name}_{timestamp}_{uuid.uuid4().hex[:6]}"

    @staticmethod
    def generate_collection_name_for_file(file: str):
        with open(file, "rb") as f:
            return f'document_{os.path.basename(file)}_{hashlib.sha256(f.read()).hexdigest()}'
