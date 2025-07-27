# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from platform import processor

import magic

from botserver.lib.processors.pdf import PDFProcessor
from botserver.lib.processors.source_code import SourceCodeProcessor
from botserver.lib.processors.word import WordProcessor
from botserver.lib.zulip_client import ZulipBotClient


class FileDataExtractor:
    SOURCE_CODE_MIME_TYPES = {
        'text/x-script.python'  : 'python',
        'text/x-python'         : 'python',
        'text/x-php'            : 'php',
        'text/javascript'       : 'javascript',
        'application/javascript': 'javascript',
        'application/json'      : 'json',
        'text/plain'            : 'text',
        'text/x-shellscript'    : 'bash',
        'text/x-c++src'         : 'cpp',
        'text/x-java-source'    : 'java',
        'text/x-ruby'           : 'ruby',
        'text/x-go'             : 'go',
        'text/x-csrc'           : 'c',
        'text/x-scala'          : 'scala',
    }

    @staticmethod
    def get_content(file: str, zulip_client: ZulipBotClient) -> str:
        kind = magic.from_file(file, mime=True)

        match kind:
            case 'application/pdf':
                return PDFProcessor(zulip_client=zulip_client, file=file).process()
            case 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                return WordProcessor(zulip_client=zulip_client, file=file).process()
            case _ if kind in FileDataExtractor.SOURCE_CODE_MIME_TYPES:
                language = FileDataExtractor.SOURCE_CODE_MIME_TYPES[kind]
                return SourceCodeProcessor(zulip_client=zulip_client, file=file, language=language).process()
            case _:
                return f"⚠️ Unsupported file type: `{kind}`"
