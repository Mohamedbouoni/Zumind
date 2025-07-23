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
import docx


class WordProcessor(BaseFileProcessor):

    def process(self) -> str:
        doc = docx.Document(self.file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
