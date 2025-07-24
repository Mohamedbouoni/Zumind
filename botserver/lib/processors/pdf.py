# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.lib.processors.base import BaseFileProcessor

import pdfplumber


class PDFProcessor(BaseFileProcessor):

    def process(self) -> str:
        with pdfplumber.open(self.file) as pdf:
            text = "\n".join([page.extract_text() for page in pdf.pages])
        return text.strip()
