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
        # Scripting languages
        'text/x-script.python'  : 'python',
        'text/x-python'         : 'python',
        'text/x-php'            : 'php',
        'text/javascript'       : 'javascript',
        'application/javascript': 'javascript',
        'text/x-shellscript'    : 'bash',
        'text/x-perl'           : 'perl',
        'text/x-lua'            : 'lua',
        'text/x-powershell'     : 'powershell',
        'text/x-ruby'           : 'ruby',

        # Compiled languages
        'text/x-csrc'           : 'c',
        'text/x-c++src'         : 'cpp',
        'text/x-java-source'    : 'java',
        'text/x-go'             : 'go',
        'text/x-scala'          : 'scala',
        'text/x-fortran'        : 'fortran',
        'text/x-asm'            : 'assembly',

        # Markup & template files
        'text/html'             : 'html',
        'text/xml'              : 'xml',
        'text/x-jinja2-template': 'jinja2',

        # Data serialization formats
        'application/json'      : 'json',
        'text/yaml'             : 'yaml',
        'text/x-toml'           : 'toml',

        # Build configuration files
        'text/x-makefile'       : 'makefile',
        'text/x-dockerfile'     : 'dockerfile',
        'text/x-cmake'          : 'cmake',

        # Other programming-related files
        'text/x-matlab'         : 'matlab',
        'text/x-r'              : 'r',
        'text/x-verilog'        : 'verilog',
        'text/x-vhdl'           : 'vhdl',
        'text/x-glsl'           : 'glsl',
        'text/x-blend'          : 'blend',
        'text/x-cuda'           : 'cuda',
        'text/x-objc'           : 'objective-c',
        'text/x-swift'          : 'swift',
        'text/x-kotlin'         : 'kotlin',
        'text/x-rust'           : 'rust',
        'text/x-haskell'        : 'haskell',
        'text/x-lisp'           : 'lisp',
        'text/x-scheme'         : 'scheme',
        'text/x-tcl'            : 'tcl',
        'text/x-tk'             : 'tk',
        'text/x-erlang'         : 'erlang',
        'text/x-eiffel'         : 'eiffel',
        'text/x-pascal'         : 'pascal',
        'text/x-delphi'         : 'delphi',
        'text/x-ada'            : 'ada',
        'text/x-vbnet'          : 'vb.net',
        'text/x-csharp'         : 'csharp',
        'text/x-vala'           : 'vala',
        'text/x-coq'            : 'coq',
        'text/x-agda'           : 'agda',
        'text/x-idl'            : 'idl',
        'text/x-lean4'          : 'lean4'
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
